"""Typed error hierarchy for terraform-cost-diff."""

from __future__ import annotations

MAX_MESSAGE_LENGTH = 200


class TerraformCostDiffError(Exception):
    """Base error for every failure raised by terraform-cost-diff.

    Attributes:
        code: Stable machine-readable error code, always
            ``"terraform_cost_diff_error"``.

    Messages never contain secrets and are truncated to 200 characters.
    """

    code = "terraform_cost_diff_error"

    def __init__(self, message: str) -> None:
        super().__init__(message[:MAX_MESSAGE_LENGTH])
