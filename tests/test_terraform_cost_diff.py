"""Package-level tests: version, exports and the typed error."""

from __future__ import annotations

import terraform_cost_diff as pkg
from terraform_cost_diff import TerraformCostDiffError


def test_version() -> None:
    assert pkg.__version__ == "0.1.0"


def test_all_exports_exist() -> None:
    for name in pkg.__all__:
        assert getattr(pkg, name) is not None


def test_error_code_is_stable() -> None:
    assert TerraformCostDiffError.code == "terraform_cost_diff_error"


def test_error_message_is_truncated() -> None:
    error = TerraformCostDiffError("x" * 500)
    assert len(str(error)) == 200
