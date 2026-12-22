"""Pure assessment of a disposable text change. No GitHub or live merge adapter."""
import hashlib
import json
import re
from datetime import datetime

from shadow_checks import Check, Inventory, Run, assess


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verdict(label, reason, action):
    return dict(recommendation=label, reason=reason, next_action=action)


def blocked(reason):
    return verdict("Blocked", reason, "Resolve the blocker and request a fresh review.")


def human(reason):
    return verdict("Needs human judgement", reason, "Ask the owner to review the consequences.")


class InvalidEvidence(ValueError):
    pass


def require(condition, reason="Incomplete or malformed rehearsal evidence."):
    if not condition:
        raise InvalidEvidence(reason)


def fields(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()))


def token(name):
    return isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}", name)


def names(items):
    require(isinstance(items, list) and all(map(token, items)) and len(items) == len(set(items)))
    return frozenset(items)


def context(snapshot):
    fields(snapshot, "kind policy host evidence as_of")
    require(snapshot["kind"] == "shadow-rehearsal/v1")
    host, policy, evidence = snapshot["host"], snapshot["policy"], snapshot["evidence"]
    fields(host, "repository branch base head change_id builder coordinator reviewer "
                 "open draft mergeable owner_decided complete paths run event")
    require(re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", host["repository"]))
    require(all(token(host[k]) for k in ("change_id", "branch", "run", "builder", "coordinator", "reviewer")))
    require(token(policy["version"]) and all(re.fullmatch("[0-9a-f]{40}", host[k]) for k in ("base", "head")))
    require(host["head"] != host["base"])
    for paths in (host["paths"], policy["scope"]):
        require(isinstance(paths, list) and paths and len(paths) == len(set(paths)))
        for path in paths:
            require(re.fullmatch(r"[a-zA-Z0-9_./-]{1,255}", path)
                    and not set(path.split("/")) & {"", ".", ".."})
    require(len(names(evidence["references"])) == 4, "Missing checks, review, verification or QA reference.")
    require(re.fullmatch(r"[0-9T:Z-]{20}", snapshot["as_of"]))
    record = {key: host[key] for key in ("repository", "change_id", "reviewer", "branch",
                                         "base", "head", "run")}
    return dict(record, policy=policy["version"], as_of=snapshot["as_of"],
                scope=policy["scope"], references=evidence["references"])


def application_scope(policy):
    return policy.get("trial_scope") == "application"


def validate(snapshot, change):
    host, policy, evidence = snapshot["host"], snapshot["policy"], snapshot["evidence"]
    application = application_scope(policy)
    fields(policy, "version repository branch base scope required optional dispatch_only production_on_merge prose"
           + (" trial_scope" if application else ""))
    require(isinstance(policy["prose"], dict))
    fields(evidence, "subject checks reviews threads verification qa reversible impact isolated "
                     "verified_at references check_run verifier verified_revision"
           + (" assessment" if application else ""))
    require(token(evidence["verifier"]) and evidence["verifier"].casefold() not in
            {host[role].casefold() for role in ("builder", "coordinator", "reviewer")},
            "Independent verification is required.")
    require(evidence["verified_revision"] == [host["base"], host["head"]],
            "The verifier checked another revision.")
    subject = [host, policy, change]
    if application:
        subject.append(evidence["assessment"])
    require(evidence["subject"] == fingerprint(subject),
            "The revision, diff, scope or policy changed. Earlier verification no longer applies.")
    require(host["reviewer"].casefold() not in {host["builder"].casefold(), host["coordinator"].casefold()},
            "The reviewer is also the builder or coordinator.")
    require(host["complete"] is True and host["open"] is True and host["draft"] is False
            and host["mergeable"] is True and host["owner_decided"] is False,
            "A complete, open candidate awaiting a human decision is required.")
    require(host["event"] == "pull_request" and evidence["check_run"] == host["run"],
            "Checks must cover the current pull request run.")
    require(type(evidence["threads"]) is int and evidence["threads"] == 0 and evidence["reviews"] == "clear",
            "Reviews or discussion threads remain unresolved.")
    require(evidence["isolated"] is True and evidence["verification"] == evidence["qa"] == "passed",
            "Isolated verification and QA must both pass.")
    clock = "%Y-%m-%dT%H:%M:%SZ"
    age = datetime.strptime(snapshot["as_of"], clock) - datetime.strptime(evidence["verified_at"], clock)
    require(0 <= age.total_seconds() <= 900, "Verification is outside the rehearsal freshness window.")
    require(isinstance(evidence["checks"], list))
    for row in evidence["checks"]:
        require(isinstance(row, list) and len(row) == 2 and token(row[0]) and token(row[1]))
    require(names(policy["dispatch_only"]) <= names(policy["optional"]))
    names(policy["required"])


# Keep reports of known hazards visible even when other evidence is incomplete.
# Only fixed descriptions leave the reviewer, never raw operator or candidate text.
HAZARDS = {
    "overcharge": "Reported risk of a customer overcharge.",
    "access": "Reported risk of unrestricted edit access.",
    "invoices": "Reported risk of deleting invoices.",
    "unauthorised": "Reported risk of an unauthorised charge.",
    "lost-orders": "Reported risk of losing customer orders.",
}


def inventory_problem(policy, reason):
    # Application trials require a verified target inventory before giving advice.
    return blocked(reason) if application_scope(policy) else human(reason)


def review(snapshot, change):
    """Assess the observation at its simulated clock. Never return raw input errors."""
    result = assess_packet(snapshot, change)
    # A missing reference or malformed context must not suppress a safety warning.
    try:
        warning = HAZARDS.get(snapshot["evidence"]["assessment"]["customer_harm"])
    except (KeyError, TypeError):
        warning = None
    if warning:
        return {**result, **blocked(warning + " " + result["reason"]),
                "next_action": "Alert the owner immediately and resolve the blocker."}
    return result


def assess_packet(snapshot, change):
    record = {}
    try:
        record = context(snapshot)
        policy = snapshot["policy"]
        if not policy.get("required") or policy.get("optional") is None:
            return {**record, **inventory_problem(policy, "The target check inventory is unavailable.")}
        validate(snapshot, change)
        evidence = snapshot["evidence"]
        record.update(subject=evidence["subject"], verifier=evidence["verifier"])
        result = evaluate(snapshot["host"], policy, evidence, change)
    except InvalidEvidence as exc:
        result = blocked(str(exc))
    except (KeyError, TypeError, ValueError, RecursionError):
        result = blocked("Malformed rehearsal evidence.")
    return {**record, **result}


def evaluate(host, policy, evidence, change):
    run = Run(host["repository"], host["branch"], host["base"], host["head"],
              host["event"], host["run"])
    inventory = Inventory(policy["repository"], policy["branch"], policy["base"],
                          frozenset(policy["required"]), frozenset(policy["optional"]))
    if not inventory.applies_to(run):
        return inventory_problem(policy, "The target check inventory is contradictory or belongs to another target.")
    checks = [Check(name, result, run) for name, result in evidence["checks"]]
    outcome = assess(run, inventory, checks, {(run, name) for name in policy["dispatch_only"]})
    if outcome == "blocked":
        return blocked("Required results are missing or reported checks are unresolved.")
    content = classify_change(change, host, policy, evidence)
    if outcome == "human" and content["recommendation"] != "Blocked":
        return human("The job inventory or check identity is uncertain.")
    return content


def prose_correction(old, new):
    # Require both the trusted operator designation and the toy guide grammar.
    if not re.fullmatch(r"(?:Read|This is|Here is) teh (?:sample |short |new )?"
                        r"(?:guide|introduction|example|overview)\.\n?", old):
        return False
    return old.replace(" teh ", " the ") == new


def additive_test(old, new):
    # Disposable count fixture only. Match the entire module, never execute it.
    case = re.compile(r'def (test_[a-z][a-z0-9_]{0,63})\(\):\n    assert len\("([a-z ]*)"\) == ([0-9]+)\n')
    if not new.startswith(old) or not case.fullmatch(new[len(old):].lstrip("\n")):
        return False
    seen = set()
    offset = 0
    while offset < len(new):
        match = case.match(new, offset)
        if not match:
            return False
        name, sample, count = match.groups()
        if name in seen or count != str(len(sample)):
            return False
        seen.add(name)
        offset = match.end()
        while offset < len(new) and new[offset] == "\n":
            offset += 1
    return True


def application_risk(policy, assessment):
    fields(assessment, "customer_harm affected_tests rollback failure_plan business_decision protected")
    harm = assessment["customer_harm"]
    require(harm in ("bounded", "uncertain"), "Customer harm is unsafe or unknown.")
    require(type(policy["production_on_merge"]) is bool, "Unknown deployment effect.")
    require(assessment["affected_tests"] == "passed", "Affected behaviour lacks passing tests.")
    require(assessment["rollback"] == "verified" and assessment["failure_plan"] == "verified",
            "Rollback and deployment failure plans must be verified.")
    if harm == "uncertain":
        return human("The assessed customer impact needs judgement.")
    if assessment["protected"] is not False or assessment["business_decision"] is not False:
        return human("Protected work or a business decision requires the owner.")


def application_example(path, old, new):
    """Closed set of toy changes. Never infer safety from a filename or risk label."""
    if (path == "ui/focus.css" and old == "button:focus-visible { outline: none; }"
            and new == "button:focus-visible { outline: 2px solid currentColor; }"):
        return "Restore the keyboard focus outline."
    if (path == "app/pagination.py" and old == "def pages(total, size):\n    return total // size\n"
            and new == old.replace("total //", "(total + size - 1) //")):
        return "Include the last partial page for positive page sizes."
    if (path == "ui/filters.html" and old == '<option value="recent">Recent</option>'
            and new == old + '<option value="title">Title</option>'):
        return "Expose the existing title sort option without changing the default."
    return None


def classify_change(change, host, policy, evidence):
    fields(change, "before after")
    before, after = change["before"], change["after"]
    require(isinstance(before, dict) and isinstance(after, dict))
    paths = sorted(before.keys() | after.keys())
    require(paths and paths == sorted(host["paths"]), "Changed paths disagree with the full diff.")
    require(all(isinstance(text, str) and "\x00" not in text
                for files in (before, after) for text in files.values()))
    require(all(before.get(path) != after.get(path) for path in paths), "Empty change in the diff.")
    tests = [p for p in paths if re.fullmatch(r"tests/unit/test_[A-Za-z0-9_.-]+\.py", p)]
    for path in tests:
        if not additive_test(before.get(path, ""), after.get(path, "")):
            return blocked("The test change may weaken coverage or change execution.")
    application = application_scope(policy)
    if application:
        risk = application_risk(policy, evidence["assessment"])
        if risk:
            return risk
    elif policy["production_on_merge"] is not False:
        return human("Production effects have not been ruled out.")
    if sorted(policy["scope"]) != paths:
        return human("Changed paths differ from the approved scope.")
    if evidence["reversible"] is not True or evidence["impact"] != "bounded":
        return human("Consequences or reversibility require judgement.")
    if len(paths) != 1:
        return human("Mixed files or a rename need individual review.")
    path = paths[0]
    if tests and re.fullmatch(r"tests/unit/test_[A-Za-z0-9_]+\.py", path):
        reason = "One isolated count test was added without altering existing tests."
    elif (path in {"README.md", "docs/README.md"} and before.get(path) == policy["prose"].get(path)
          and prose_correction(before.get(path, ""), after.get(path, ""))):
        reason = "Only one spelling correction in plain prose changed."
    else:
        reason = application_example(path, before.get(path), after.get(path)) if application else None
        if not reason:
            return human("The content or path is outside the narrow rehearsal examples.")
    if policy["production_on_merge"]:
        reason += " Human merge deploys. Customer impact is bounded and recovery verified."
    return verdict("Would merge", reason + " Required checks, verification and QA passed.",
                   "Wait for the human decision. No merge was performed.")


def unique_fields(items):
    obj = dict(items)
    require(len(items) == len(obj))
    return obj


def main():
    import sys

    try:
        snapshot, change = (json.loads(item, object_pairs_hook=unique_fields)
                            for item in json.load(sys.stdin))
        result = review(snapshot, change)
    except (TypeError, ValueError, RecursionError):
        result = blocked("Invalid rehearsal packet.")
    print(json.dumps(result, sort_keys=True))
