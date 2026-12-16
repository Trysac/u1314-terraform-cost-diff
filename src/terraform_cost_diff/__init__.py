"""Terraform plan JSON to per-resource monthly cost diff as Markdown.

Reads ``terraform show -json`` output, matches each resource change
(create, update, delete, replace) against a versioned public price
file, and renders a Markdown table suitable for a pull request
comment. Unknown resources are listed as unpriced and never guessed.
"""

from __future__ import annotations

from .cli import main
from .diff import CostRow, DiffResult, compute_diff, provider_for
from .errors import TerraformCostDiffError
from .markdown import render_markdown
from .plan import Action, ResourceChange, parse_plan
from .prices import PriceBook, PriceEntry, load_bundled_prices, load_prices

__all__ = [
    "Action",
    "CostRow",
    "DiffResult",
    "PriceBook",
    "PriceEntry",
    "ResourceChange",
    "TerraformCostDiffError",
    "__version__",
    "compute_diff",
    "load_bundled_prices",
    "load_prices",
    "main",
    "parse_plan",
    "provider_for",
    "render_markdown",
]

__version__ = "0.1.0"
