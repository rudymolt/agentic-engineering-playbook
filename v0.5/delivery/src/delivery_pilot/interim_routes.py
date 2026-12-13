"""One route resolver for durable worker intent, host dispatch, and acceptance."""
from __future__ import annotations

from typing import Any


def route_name(operation: dict[str, Any]) -> str:
    if "escalated_verify" in operation:
        return "escalated_verify"
    if "escalated_slot" in operation:
        return "escalation"
    phase = operation["phase"]
    if phase == "stack-final-qa":
        return "qa"
    if phase == "diagnosis":
        return "diagnosis"
    if phase in {"repair", "build"}:
        return "build"
    if phase in {"repair-verify", "verify", "stack-verify", "stack-final-ci", "stack-final-review"}:
        return "verify"
    return phase


def route_for_operation(approval: dict[str, Any], operation: dict[str, Any]) -> dict[str, str]:
    if route_name(operation) == "escalation":
        route = approval["escalation_policy"]["route"]
        return {key: route[key] for key in ("model", "effort")}
    return configured_route(approval["routes"], operation)


def configured_route(routes: dict[str, Any], operation: dict[str, Any]) -> dict[str, str]:
    name = route_name(operation)
    if name == "qa" and name not in routes:
        name = "verify"
    if name == "escalated_verify" and name not in routes:
        return {"model": "gpt-6-sol", "effort": "high"}
    return {key: routes[name][key] for key in ("model", "effort")}
