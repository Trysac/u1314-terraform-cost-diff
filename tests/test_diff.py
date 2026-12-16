"""Tests for terraform_cost_diff.diff."""

from __future__ import annotations

from pathlib import Path

import pytest

from terraform_cost_diff import (
    Action,
    ResourceChange,
    compute_diff,
    load_bundled_prices,
    parse_plan,
    provider_for,
)

FIXTURES = Path(__file__).parent / "fixtures"
BOOKS = load_bundled_prices()


def _change(
    address: str,
    resource_type: str,
    action: Action,
    before: dict[str, object] | None = None,
    after: dict[str, object] | None = None,
) -> ResourceChange:
    return ResourceChange(address, resource_type, action, before or {}, after or {})


def test_aws_fixture_diff() -> None:
    changes = parse_plan((FIXTURES / "aws_plan.json").read_text(encoding="utf-8"))
    result = compute_diff(changes, BOOKS)
    assert [row.address for row in result.rows] == [
        "aws_instance.web",
        "aws_instance.db",
        "aws_instance.old",
        "aws_nat_gateway.gw",
    ]
    assert result.total == pytest.approx(47.88)
    assert result.unpriced == (("aws_s3_bucket.data", Action.UPDATE),)
    db = result.rows[1]
    assert db.action == Action.REPLACE
    assert db.before == pytest.approx(15.03)
    assert db.after == pytest.approx(30.06)
    assert db.delta == pytest.approx(15.03)


def test_gcp_fixture_diff() -> None:
    changes = parse_plan((FIXTURES / "gcp_plan.json").read_text(encoding="utf-8"))
    result = compute_diff(changes, BOOKS)
    assert result.total == pytest.approx(6.31)
    assert result.unpriced == (("google_compute_instance.unknown", Action.UPDATE),)
    assert result.rows[0].delta == pytest.approx(12.21)
    assert result.rows[1].delta == pytest.approx(-6.10)
    assert result.rows[2].delta == pytest.approx(0.20)


def test_unknown_provider_is_unpriced() -> None:
    result = compute_diff(
        [_change("azurerm_vm.x", "azurerm_linux_virtual_machine", Action.CREATE)], BOOKS
    )
    assert result.rows == ()
    assert result.total == 0.0
    assert result.unpriced == (("azurerm_vm.x", Action.CREATE),)


def test_unpriced_size_is_not_guessed() -> None:
    result = compute_diff(
        [
            _change(
                "aws_instance.x",
                "aws_instance",
                Action.CREATE,
                after={"instance_type": "m6i.32xlarge"},
            )
        ],
        BOOKS,
    )
    assert result.rows == ()
    assert result.unpriced == (("aws_instance.x", Action.CREATE),)


def test_update_with_same_size_has_zero_delta() -> None:
    result = compute_diff(
        [
            _change(
                "aws_instance.a",
                "aws_instance",
                Action.UPDATE,
                {"instance_type": "t3.micro"},
                {"instance_type": "t3.micro"},
            )
        ],
        BOOKS,
    )
    assert result.rows[0].delta == 0.0
    assert result.total == 0.0
    assert result.unpriced == ()


def test_delete_only_uses_before_price() -> None:
    result = compute_diff(
        [_change("aws_instance.old", "aws_instance", Action.DELETE, {"instance_type": "t3.micro"})],
        BOOKS,
    )
    row = result.rows[0]
    assert row.before == pytest.approx(7.44)
    assert row.after is None
    assert row.delta == pytest.approx(-7.44)


def test_provider_for() -> None:
    assert provider_for("aws_instance") == "aws"
    assert provider_for("google_compute_instance") == "gcp"
    assert provider_for("azurerm_linux_virtual_machine") is None
