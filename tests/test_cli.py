"""Tests for the command-line interface."""

from __future__ import annotations

import importlib
import io
import json
import sys
from pathlib import Path

import pytest

from terraform_cost_diff import main

FIXTURES = Path(__file__).parent / "fixtures"


def test_cli_reads_plan_file(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(FIXTURES / "aws_plan.json")]) == 0
    out = capsys.readouterr().out
    assert "| `aws_instance.web` | create | \u2014 | $7.44 | +$7.44 |" in out
    assert "**Estimated monthly change: +$47.88**" in out
    assert "- `aws_s3_bucket.data` (update)" in out
    assert out.endswith("\n")


def test_cli_reads_stdin(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        sys, "stdin", io.StringIO((FIXTURES / "gcp_plan.json").read_text(encoding="utf-8"))
    )
    assert main(["-"]) == 0
    out = capsys.readouterr().out
    assert "+$6.31" in out
    assert "- `google_compute_instance.unknown` (update)" in out


def test_cli_price_file_override(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    plan = {
        "resource_changes": [
            {
                "address": "aws_instance.x",
                "type": "aws_instance",
                "change": {
                    "actions": ["create"],
                    "after": {"instance_type": "t3.micro"},
                },
            }
        ]
    }
    prices = {
        "provider": "aws",
        "currency": "USD",
        "entries": {
            "aws_instance.t3.micro": {
                "monthly": 1.0,
                "date": "2025-02-01",
                "source": "override fixture",
            }
        },
    }
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")
    prices_path = tmp_path / "prices.json"
    prices_path.write_text(json.dumps(prices), encoding="utf-8")
    assert main([str(plan_path), "--price-file", str(prices_path)]) == 0
    assert "+$1.00" in capsys.readouterr().out


def test_cli_missing_plan_file(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(FIXTURES / "missing_plan.json")]) == 1
    assert "error:" in capsys.readouterr().err


def test_cli_invalid_plan_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "bad.json"
    path.write_text("not json", encoding="utf-8")
    assert main([str(path)]) == 1
    assert "invalid plan JSON" in capsys.readouterr().err


def test_cli_invalid_price_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "bad_prices.json"
    path.write_text("[]", encoding="utf-8")
    assert main([str(FIXTURES / "aws_plan.json"), "--price-file", str(path)]) == 1
    assert "JSON object" in capsys.readouterr().err


def test_dunder_main_is_importable() -> None:
    importlib.import_module("terraform_cost_diff.__main__")
