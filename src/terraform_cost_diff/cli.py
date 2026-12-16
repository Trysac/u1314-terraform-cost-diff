"""Command-line interface: plan JSON in, Markdown out."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from .diff import compute_diff
from .errors import TerraformCostDiffError
from .markdown import render_markdown
from .plan import parse_plan
from .prices import load_bundled_prices, load_prices


def _read_plan(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise TerraformCostDiffError(f"cannot read plan file: {exc}") from exc


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="terraform-cost-diff",
        description=(
            "Render a per-resource monthly cost diff from a Terraform plan "
            "JSON (``terraform show -json``) as Markdown."
        ),
    )
    parser.add_argument(
        "plan",
        help="path to the plan JSON file, or '-' to read it from stdin",
    )
    parser.add_argument(
        "--price-file",
        action="append",
        default=None,
        metavar="FILE",
        help=(
            "extra price file (JSON); replaces the bundled book of its "
            "provider and may be given more than once"
        ),
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return the process exit code.

    Prints the Markdown cost diff to stdout. On error, prints a single
    ``error:`` line to stderr and returns 1.
    """
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        data = _read_plan(args.plan)
        changes = parse_plan(data)
        books = load_bundled_prices()
        for price_path in args.price_file or []:
            book = load_prices(price_path)
            books[book.provider] = book
        result = compute_diff(changes, books)
    except TerraformCostDiffError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(render_markdown(result))
    return 0
