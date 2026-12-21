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
class Inventory:
    repository: str
    branch: str
    base: str
    required: frozenset[str]
    optional: frozenset[str]


@dataclass(frozen=True)
class Check:
    name: str
    result: str
    run: Run


def assess(run, policy, checks, inapplicable):
    """Compare normalized results with independently supplied fixture evidence."""
    if run is None or checks is None or not all(vars(run).values()):
        return "blocked"
    if (policy is None or policy.repository != run.repository
            or policy.branch != run.branch or policy.base != run.base
            or not policy.required or policy.optional is None or policy.required & policy.optional):
        return "human"
    seen = set()
    unknown = False
    for check in checks:
        if check.run != run or check.name in seen:
            return "blocked"
        seen.add(check.name)
        if check.name not in policy.required and check.name not in policy.optional:
            unknown = True
        if (check.result == "SKIPPED" and check.name in policy.optional
                and inapplicable and (run, check.name) in inapplicable):
            continue
        if check.result != "SUCCESS":
            return "blocked"
    if not policy.required.issubset(seen):
        return "blocked"
    return "human" if unknown else "clear"
