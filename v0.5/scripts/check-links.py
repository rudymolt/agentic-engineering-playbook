#!/usr/bin/env python3
"""Link and file-reference integrity checks for the current playbook trees.

Verifies that every relative markdown link, HTML href/src, and backticked file
reference in skill instructions resolves to a real file, so a rename or delete
turns CI red instead of rotting silently.

Scan live guides, selected indexes, examples and package links. Index entries
link to historical records without making their prose live instructions.
Check inline links against Markdown headings and explicit HTML anchors.
"""

from __future__ import annotations

import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[2]

TOP_LEVEL_FILES = ("README.md", "AGENTS.md", "CLAUDE.md", "CONTEXT.md", "GLOSSARY.md",
                   "index.html", "STATUS.md", "analysis/STATUS.md", "planning/STATUS.md")
INDEXES = {
    "analysis/STATUS.md": ("*.md", "field-reports/*.md"),
    "docs/README.md": ("cloud-skill-provisioning/*.md",),
}
SCAN_TREES = ("v0.5", "bench", "references", "docs")
EXCLUDED_DIR_NAMES = {"__pycache__", "node_modules", ".git", "backups"}
EXCLUDED_REL_PREFIXES = (("bench", "results"), ("bench", "profiles"))

# Intentional placeholders (worked examples and patterns, not real files).
# Each entry must remain referenced somewhere AND must not resolve to a real
# file — either violation fails the check, so this list cannot rot.
ALLOWED_PLACEHOLDERS: frozenset[str] = frozenset()

# Directory heads that bootstrap creates in a target project. In playbook prose
# they are project-relative, never references into this repository's root.
PROJECT_LAYOUT_HEADS = frozenset({"planning", "archive", "docs", ".agents", ".playbook-base"})

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_REF_RE = re.compile(r"""(?:href|src)=["']([^"']+)["']""")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
SKILL_FILE_RE = re.compile(r"`([A-Za-z0-9_.{}/-]+\.(?:py|md|yml|yaml|html))`")
BUNDLED_ROOT = Path('v0.5/bundles/mattpocock-skills')
# Verbatim upstream glossary/map examples; actual support links remain checked.
BUNDLED_SAMPLE_LINKS = {
    'domain-modeling/GLOSSARY-FORMAT.md': {
        './src/ordering/GLOSSARY.md', './src/billing/GLOSSARY.md',
        './src/fulfillment/GLOSSARY.md',
    },
    'wayfinder/SKILL.md': {'link'},  # closed-ticket placeholder in the map template
}
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "javascript:", "data:", "tel:")


def scan_files(root: Path) -> list[Path]:
    files = [root / name for name in TOP_LEVEL_FILES if (root / name).is_file()]
    for tree in SCAN_TREES:
        base = root / tree
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if path.suffix not in {".md", ".html"} or not path.is_file():
                continue
            rel = path.relative_to(root).parts
            if any(part in EXCLUDED_DIR_NAMES for part in rel):
                continue
            if any(rel[: len(prefix)] == prefix for prefix in EXCLUDED_REL_PREFIXES):
                continue
            files.append(path)
    return files


def is_checkable(target: str) -> bool:
    # Leading "/" means site-root-relative (GitHub Pages) or a worked example of
    # an absolute path — neither resolves against the repo tree.
    if not target or target.startswith(("#", "/")) or "{" in target:
        return False
    return not target.lower().startswith(EXTERNAL_PREFIXES)


def prose(text: str) -> str:
    """Mask fenced examples without changing line numbers."""
    fence = None
    lines = []
    for line in text.splitlines():
        if fence:
            if fence.fullmatch(line):
                fence = None
        elif match := re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            marker = match[1]
            fence = re.compile(rf" {{0,3}}{marker[0]}{{{len(marker)},}}\s*")
        else:
            lines.append(line)
            continue
        lines.append("")
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), "\n".join(lines), flags=re.S)


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and (key == "id" or (tag == "a" and key == "name")):
                self.ids.add(value)


def anchors(path: Path) -> set[str]:
    text = path.read_text()
    parser = Anchors()
    if path.suffix == ".html":
        parser.feed(text)
        return parser.ids
    text = prose(text)
    parser.feed(INLINE_CODE.sub("", text))
    slugs = set()
    headings = r"^ {0,3}(?:#{1,6}[ \t]+(.+)|([^ \t\n].*)\n {0,3}(?:=+|-+)[ \t]*$)"
    for match in re.finditer(headings, text, re.M):
        title = re.sub(r"[ \t]+#+[ \t]*$", "", match[1]).strip() if match[1] else match[2].strip()
        title = INLINE_CODE.sub(lambda m: html.escape(m[2]), title)
        title = MD_LINK_RE.sub(lambda m: m[0].split("](")[0][1:], title)
        title = html.unescape(re.sub(r"<[^>]+>", "", title))
        base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
        slug = base
        i = 0
        while slug in slugs:
            i += 1
            slug = f"{base}-{i}"
        slugs.add(slug)
    return slugs | parser.ids


def extract_references(path: Path, text: str) -> list[tuple[int, str]]:
    """(line, target) pairs for every checkable reference in the file."""
    if path.suffix == ".md":
        text = INLINE_CODE.sub("", prose(text))
        pattern = MD_LINK_RE
    else:
        pattern = HTML_REF_RE
    refs = []
    for match in pattern.finditer(text):
        target = match.group(1)
        if is_checkable(target) or (target.startswith("#") and len(target) > 1 and "{" not in target):
            refs.append((text.count("\n", 0, match.start()) + 1, target))
    return refs


def skill_reference_candidates(path: Path, target: str, root: Path) -> list[Path]:
    """Resolution candidates for backticked file references in SKILL.md.

    Skills speak about playbook files and about files in the *target project*;
    project-relative names resolve against the templates that create them, so
    a renamed template breaks every skill that mentions it.
    """
    v03 = root / "v0.5"
    templates = v03 / "templates"
    candidates = [
        path.parent / target,
        v03 / target,
        root / target,
        v03 / "scripts" / target,
        templates / target,
    ]
    if target.startswith("planning/"):
        candidates.append(templates / "planning-template" / target[len("planning/"):])
    # `.agents/skills/...` is where bootstrap installs the playbook-local skills
    # in a target project; the sources live under v0.5/skills/.
    if target.startswith(".agents/skills/"):
        candidates.append(v03 / "skills" / target[len(".agents/skills/"):])
    return candidates


def prose_reference_anchored(path: Path, target: str, root: Path) -> bool:
    """True when a prose backtick reference points into a directory that really
    exists (relative to the file, v0.5/, or the repo root) — meaning the full
    path is checkable. References into hypothetical trees (`docs/adr/...`,
    worked-example project layouts like `meettrack/...`) have no such anchor
    and are skipped rather than reported."""
    head = target.split("/", 1)[0]
    if head == "..":
        return True
    if head in PROJECT_LAYOUT_HEADS:
        # The repository runs its own playbook, so it carries a real
        # planning/, archive/, docs/, and .agents/ at the root. Playbook prose
        # that uses those heads describes the *target project's* layout, so the
        # root copy must not turn worked examples into checkable references.
        return any((base / head).is_dir() for base in (path.parent, root / "v0.5"))
    return any((base / head).is_dir() for base in (path.parent, root / "v0.5", root))


def check_repo(root: Path, placeholders: frozenset[str] = ALLOWED_PLACEHOLDERS,
               ) -> tuple[list[str], int, int]:
    """Return (problems, files_scanned, references_checked)."""
    problems: list[str] = []
    checked = 0
    placeholder_referenced: dict[str, bool] = {entry: False for entry in placeholders}
    files = scan_files(root)

    for name, patterns in INDEXES.items():
        index = root / name
        if not index.is_file() and any(entry.is_file() for pattern in patterns
                                       for entry in index.parent.glob(pattern)):
            problems.append(f"{name}: missing index")

    anchor_cache = {}
    for path in files:
        text = path.read_text(errors="ignore")
        rel = path.relative_to(root)
        bundled = rel.is_relative_to(BUNDLED_ROOT)
        sample_links = BUNDLED_SAMPLE_LINKS.get(str(rel.relative_to(BUNDLED_ROOT)), set()) if bundled else set()
        linked = set()
        for line, url in extract_references(path, text):
            target, _, fragment = url.partition("#")
            target = unquote(target.split("?", 1)[0])
            if target in sample_links:
                continue
            checked += 1
            dest = (path.parent / target if target else path).resolve()
            resolved = dest.exists()
            linked.add(dest)
            if target in placeholders:
                placeholder_referenced[target] = True
                if resolved:
                    problems.append(
                        f"{rel}:{line}: allowlisted placeholder '{target}' now matches a real "
                        "file — remove it from ALLOWED_PLACEHOLDERS in check-links.py"
                    )
                continue
            if not resolved:
                problems.append(f"{rel}:{line}: broken link '{target}' (missing)")

            elif fragment and dest.is_relative_to(root.resolve()) and dest.is_file() and dest.suffix in {".md", ".html"}:
                if dest not in anchor_cache:
                    anchor_cache[dest] = anchors(dest)
                if unquote(fragment) not in anchor_cache[dest]:
                    problems.append(f"{rel}:{line}: missing anchor in '{url}'")

        for pattern in INDEXES.get(rel.as_posix(), ()):
            for entry in sorted(path.parent.glob(pattern)):
                if entry != path and entry.resolve() not in linked:
                    problems.append(f"{rel}: missing index entry for {entry.relative_to(path.parent)}")

        # Backticked file references. SKILL.md files are checked strictly,
        # including bare names (skills routinely name target-project files,
        # resolved via the templates that create them). Other markdown is
        # checked only for path-shaped references anchored in a real directory
        # — prose describing hypothetical trees (`docs/adr/...`, fixture
        # project layouts) is skipped, not reported. CHANGELOG.md is exempt:
        # historical entries name files as they were at the time.
        # Upstream backtick paths describe optional consumer files to inspect or
        # create, rather than Playbook-owned templates. Relative links above
        # still check the complete supporting-file tree.
        if path.suffix == ".md" and path.name != "CHANGELOG.md" and not bundled:
            is_skill = path.name == "SKILL.md"
            for match in SKILL_FILE_RE.finditer(text):
                target = match.group(1)
                if not is_checkable(target):
                    continue
                if not is_skill and ("/" not in target
                                     or not prose_reference_anchored(path, target, root)):
                    continue
                checked += 1
                if not any(c.exists() for c in skill_reference_candidates(path, target, root)):
                    line = text.count("\n", 0, match.start()) + 1
                    problems.append(
                        f"{rel}:{line}: file reference '{target}' resolves to nothing "
                        "(checked the file's dir, v0.5/, repo root, v0.5/scripts/, v0.5/templates/)"
                    )

    for entry, referenced in sorted(placeholder_referenced.items()):
        if not referenced:
            problems.append(
                f"allowlist: placeholder '{entry}' is no longer referenced anywhere — "
                "remove it from ALLOWED_PLACEHOLDERS in check-links.py"
            )

    return problems, len(files), checked


def main() -> int:
    problems, files_scanned, references_checked = check_repo(ROOT)
    if problems:
        print("Link integrity checks failed:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print(
        f"Link integrity checks passed: {references_checked} references across "
        f"{files_scanned} files, placeholder allowlist current."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
