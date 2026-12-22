"""Preserve existing command owners when installing the two communication skills."""
from pathlib import Path

import conductor_setup
import template_base
from local_skill_inventory import read_regular


NAMES = ("bro", "in-your-own-words")


def candidates(project: Path, name: str):
    """Check flat and bucketed project skills, legacy commands and separate installers."""
    yield Path(".playbook/personal-skills") / name
    for root in (".agents/skills", ".claude/skills", ".codex/skills", ".claude/commands"):
        legacy = root == ".claude/commands"
        entry = f"{name}.md" if legacy else name
        yield Path(root) / entry
        directory = project / root
        if directory.parent.is_symlink() or directory.is_symlink() or not directory.is_dir():
            continue
        for bucket in directory.iterdir():
            target = bucket / entry
            # A bucket may itself be a directory alias. Probe only the named entry.
            if (target if legacy else target / "SKILL.md").is_file():
                yield Path(root) / bucket.name / entry


def reviews(project: Path) -> list[str]:
    state = project / ".playbook-state.yml"
    try:
        owned = template_base.read_provenance(state.read_text()).get("files", {}) if state.is_file() else {}
    except ValueError as error:
        return [f"Cannot verify skill ownership: {error}"]
    problems = []
    for name in NAMES:
        canonical = Path(".agents/skills") / name
        base = Path(template_base.BASE_DIR) / canonical
        files = ("SKILL.md", "agents/openai.yaml")
        managed = all(
            owned.get(str(canonical / f), {}).get("template") == f"v0.5/skills/{name}/{f}"
            for f in files
        )
        if not managed and any(str(canonical / f) in owned for f in files):
            problems.append(f"{canonical}: restore complete template ownership before setup")
        for root in (canonical, base):
            for file in files:
                try:
                    read_regular(project, str(root / file))
                except (OSError, ValueError) as error:
                    problems.append(str(error))

        for relative in (base, *candidates(project, name)):
            path = project / relative
            if any((project / parent).is_symlink() for parent in relative.parents):
                problems.append(f"{relative}: reconcile linked discovery parents before setup")
                continue
            if managed and relative in (base, canonical):
                continue
            if managed and relative == Path(".claude/skills") / name and path.is_symlink():
                if path.readlink() == Path("../../.agents/skills") / name:
                    continue
            if path.exists() or path.is_symlink():
                problems.append(f"{relative}: preserve the existing command and reconcile its installer before setup")
    return problems


def link_claude(project: Path, report) -> None:
    """Use the same directory aliases during project installation and Cloud setup."""
    rows, changes, _ = conductor_setup.discovery_aliases(project, NAMES, apply=True)
    report.changed_files.extend(str(project / path) for path in changes)
    for row in rows:
        if row["status"] == "conflict":
            report.manual_reviews.append(f"{row['path']}: reconcile Claude discovery before setup")


def print_plan(project: Path) -> None:
    print("Explicit commands: bro and in-your-own-words under .agents/skills/ with .claude/skills/ links")
    for review in reviews(project):
        print(f"manual review: {review}")
