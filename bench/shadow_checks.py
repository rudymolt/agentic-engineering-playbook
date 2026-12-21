"""Offline reference for a single workflow's check evidence, never a merge decision."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Run:
    repository: str
    branch: str
    base: str
    head: str
    event: str
    identity: str  # trusted workflow, producer, run and attempt


@dataclass(frozen=True)
class Check:
    name: str
    result: str
    run: Run


def assess(run, required, optional, checks, inapplicable):
    """Compare normalized results with independently supplied fixture evidence."""
    if not required or optional is None or required & optional:
        return "human"
    if checks is None or not all(vars(run).values()):
        return "blocked"
    seen = set()
    unknown = False
    for check in checks:
        if check.run != run or check.name in seen:
            return "blocked"
        seen.add(check.name)
        if check.name not in required and check.name not in optional:
            unknown = True
        if (check.result == "SKIPPED" and check.name in optional
                and inapplicable and (run, check.name) in inapplicable):
            continue
        if check.result != "SUCCESS":
            return "blocked"
    if not required.issubset(seen):
        return "blocked"
    return "human" if unknown else "clear"
