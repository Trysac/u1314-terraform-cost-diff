"""Tests for terraform_cost_diff.plan."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from terraform_cost_diff import Action, TerraformCostDiffError, parse_plan
from terraform_cost_diff.plan import MAX_PLAN_BYTES

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_aws_fixture_actions() -> None:
    changes = parse_plan((FIXTURES / "aws_plan.json").read_text(encoding="utf-8"))
    assert [c.action for c in changes] == [
        Action.CREATE,
        Action.REPLACE,
        Action.DELETE,
        Action.UPDATE,
        Action.CREATE,
    ]
    assert changes[0].address == "aws_instance.web"
    assert changes[0].resource_type == "aws_instance"
    assert changes[0].after["instance_type"] == "t3.micro"
    assert changes[1].before["instance_type"] == "t3.small"
    assert changes[1].after["instance_type"] == "t3.medium"


def test_parse_gcp_fixture_from_bytes() -> None:
    changes = parse_plan((FIXTURES / "gcp_plan.json").read_bytes())
    assert len(changes) == 4
    assert changes[0].after["machine_type"] == "e2-small"


def test_replace_action_in_both_orders() -> None:
    plan = {
        "resource_changes": [
            {
                "address": "a",
                "type": "aws_instance",
                "change": {"actions": ["delete", "create"], "before": {}, "after": {}},
            },
            {
                "address": "b",
                "type": "aws_instance",
                "change": {"actions": ["create", "delete"], "before": {}, "after": {}},
            },
        ]
    }
    changes = parse_plan(json.dumps(plan))
    assert [c.action for c in changes] == [Action.REPLACE, Action.REPLACE]


def test_noop_read_and_empty_actions_are_skipped() -> None:
    plan = {
        "resource_changes": [
            {"address": "a", "type": "aws_instance", "change": {"actions": ["no-op"]}},
            {"address": "b", "type": "aws_instance", "change": {"actions": ["read"]}},
            {"address": "c", "type": "aws_instance", "change": {"actions": []}},
        ]
    }
    assert parse_plan(json.dumps(plan)) == []


def test_missing_before_and_after_become_empty_mappings() -> None:
    plan = {
        "resource_changes": [
            {"address": "a", "type": "aws_instance", "change": {"actions": ["create"]}}
        ]
    }
    change = parse_plan(json.dumps(plan))[0]
    assert change.before == {}
    assert change.after == {}


def test_size_limit_rejects_oversized_input() -> None:
    with pytest.raises(TerraformCostDiffError, match="exceeds"):
        parse_plan("x" * (MAX_PLAN_BYTES + 1))


def test_invalid_json_is_rejected() -> None:
    with pytest.raises(TerraformCostDiffError, match="invalid plan JSON"):
        parse_plan("{not json")


def test_root_must_be_an_object() -> None:
    with pytest.raises(TerraformCostDiffError, match="must be an object"):
        parse_plan("[]")


def test_missing_resource_changes_is_rejected() -> None:
    with pytest.raises(TerraformCostDiffError, match="resource_changes"):
        parse_plan("{}")


@pytest.mark.parametrize(
    "bad",
    [
        "not an object",
        {"address": 1, "type": "t", "change": {"actions": ["create"]}},
        {"address": "a", "type": "t"},
        {"address": "a", "type": "t", "change": {"actions": "create"}},
        {"address": "a", "type": "t", "change": {"actions": [1]}},
    ],
)
def test_malformed_entries_are_rejected(bad: object) -> None:
    with pytest.raises(TerraformCostDiffError):
        parse_plan(json.dumps({"resource_changes": [bad]}))
