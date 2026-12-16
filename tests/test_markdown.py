"""Snapshot tests for the Markdown renderer."""

from __future__ import annotations

from pathlib import Path

from terraform_cost_diff import (
    Action,
    DiffResult,
    compute_diff,
    load_bundled_prices,
    parse_plan,
    render_markdown,
)

FIXTURES = Path(__file__).parent / "fixtures"
BOOKS = load_bundled_prices()

AWS_EXPECTED = """## Monthly cost diff

| Resource | Action | Before | After | Change |
| --- | --- | --- | --- | --- |
| `aws_instance.web` | create | \u2014 | $7.44 | +$7.44 |
| `aws_instance.db` | replace | $15.03 | $30.06 | +$15.03 |
| `aws_instance.old` | delete | $7.44 | \u2014 | -$7.44 |
| `aws_nat_gateway.gw` | create | \u2014 | $32.85 | +$32.85 |

**Estimated monthly change: +$47.88**

Unpriced resources (no price entry):

- `aws_s3_bucket.data` (update)
"""

GCP_EXPECTED = """## Monthly cost diff

| Resource | Action | Before | After | Change |
| --- | --- | --- | --- | --- |
| `google_compute_instance.vm` | create | \u2014 | $12.21 | +$12.21 |
| `google_compute_instance.old` | delete | $6.10 | \u2014 | -$6.10 |
| `google_storage_bucket.logs` | create | \u2014 | $0.20 | +$0.20 |

**Estimated monthly change: +$6.31**

Unpriced resources (no price entry):

- `google_compute_instance.unknown` (update)
"""


def test_aws_snapshot() -> None:
    changes = parse_plan((FIXTURES / "aws_plan.json").read_text(encoding="utf-8"))
    assert render_markdown(compute_diff(changes, BOOKS)) == AWS_EXPECTED


def test_gcp_snapshot() -> None:
    changes = parse_plan((FIXTURES / "gcp_plan.json").read_text(encoding="utf-8"))
    assert render_markdown(compute_diff(changes, BOOKS)) == GCP_EXPECTED


def test_empty_result() -> None:
    result = DiffResult(rows=(), total=0.0, unpriced=())
    assert render_markdown(result) == "## Monthly cost diff\n\nNo cost-relevant changes.\n"


def test_unpriced_only_result() -> None:
    result = DiffResult(rows=(), total=0.0, unpriced=(("x.y", Action.CREATE),))
    assert render_markdown(result) == (
        "## Monthly cost diff\n\n"
        "| Resource | Action | Before | After | Change |\n"
        "| --- | --- | --- | --- | --- |\n\n"
        "Unpriced resources (no price entry):\n\n"
        "- `x.y` (create)\n"
    )


def test_custom_heading() -> None:
    result = DiffResult(rows=(), total=0.0, unpriced=())
    assert render_markdown(result, heading="Cost") == "## Cost\n\nNo cost-relevant changes.\n"
