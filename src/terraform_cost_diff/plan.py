"""Parsing of ``terraform show -json`` plan output."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum

from .errors import MAX_MESSAGE_LENGTH, TerraformCostDiffError

#: Maximum accepted plan JSON size (10 MiB).
MAX_PLAN_BYTES = 10 * 1024 * 1024


class Action(Enum):
    """Cost-relevant action applied to a resource by a plan.

    Members hold their Terraform action name as ``value``; use
    ``.value`` when a plain string is needed.
    """

    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    REPLACE = "replace"


@dataclass(frozen=True)
class ResourceChange:
    """One cost-relevant resource change extracted from a plan."""

    address: str
    resource_type: str
    action: Action
    before: Mapping[str, object]
    after: Mapping[str, object]


_ACTION_SETS: dict[frozenset[str], Action] = {
    frozenset({"create"}): Action.CREATE,
    frozenset({"update"}): Action.UPDATE,
    frozenset({"delete"}): Action.DELETE,
    frozenset({"create", "delete"}): Action.REPLACE,
}


def _values(change: Mapping[str, object], key: str) -> Mapping[str, object]:
    value = change.get(key)
    if isinstance(value, dict):
        return value
    return {}


def parse_plan(data: str | bytes) -> list[ResourceChange]:
    """Parse ``terraform show -json`` output into cost-relevant changes.

    Entries with no-op, read or unknown actions are skipped. Entries whose
    action set is exactly ``create``/``delete`` in either order are reported
    as :attr:`Action.REPLACE`.

    Args:
        data: Plan JSON as text or bytes (at most :data:`MAX_PLAN_BYTES`).

    Returns:
        The cost-relevant resource changes, in plan order.

    Raises:
        TerraformCostDiffError: If the input is too large, is not valid
            JSON, or does not have the shape of a Terraform plan.
    """
    size = len(data.encode("utf-8")) if isinstance(data, str) else len(data)
    if size > MAX_PLAN_BYTES:
        raise TerraformCostDiffError(f"plan JSON exceeds the {MAX_PLAN_BYTES}-byte limit")
    try:
        root: object = json.loads(data)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise TerraformCostDiffError(f"invalid plan JSON: {str(exc)[:MAX_MESSAGE_LENGTH]}") from exc
    if not isinstance(root, dict):
        raise TerraformCostDiffError("plan JSON must be an object")
    raw_changes = root.get("resource_changes")
    if not isinstance(raw_changes, list):
        raise TerraformCostDiffError("plan JSON is missing the 'resource_changes' list")
    changes: list[ResourceChange] = []
    for raw in raw_changes:
        if not isinstance(raw, dict):
            raise TerraformCostDiffError("each entry of 'resource_changes' must be an object")
        address = raw.get("address")
        resource_type = raw.get("type")
        change = raw.get("change")
        if not isinstance(address, str) or not isinstance(resource_type, str):
            raise TerraformCostDiffError("resource change entries need string 'address' and 'type'")
        if not isinstance(change, dict):
            raise TerraformCostDiffError(
                f"resource change '{address[:MAX_MESSAGE_LENGTH]}' is missing 'change'"
            )
        actions = change.get("actions")
        if not isinstance(actions, list) or not all(isinstance(a, str) for a in actions):
            raise TerraformCostDiffError(
                f"resource change '{address[:MAX_MESSAGE_LENGTH]}' has invalid 'actions'"
            )
        action = _ACTION_SETS.get(frozenset(actions))
        if action is None:
            # no-op, read or unknown action: not cost-relevant
            continue
        changes.append(
            ResourceChange(
                address=address,
                resource_type=resource_type,
                action=action,
                before=_values(change, "before"),
                after=_values(change, "after"),
            )
        )
    return changes
