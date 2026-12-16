"""Per-resource monthly cost diff computation."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from .plan import Action, ResourceChange
from .prices import PriceBook

#: Value attributes used to derive the price key size suffix.
_SIZE_ATTRIBUTES = ("instance_type", "machine_type")


def _extract_size(values: Mapping[str, object]) -> str | None:
    for attribute in _SIZE_ATTRIBUTES:
        value = values.get(attribute)
        if isinstance(value, str) and value:
            return value
    return None


def provider_for(resource_type: str) -> str | None:
    """Return the price-book provider for a Terraform resource type."""
    if resource_type.startswith("aws_"):
        return "aws"
    if resource_type.startswith("google_"):
        return "gcp"
    return None


@dataclass(frozen=True)
class CostRow:
    """One priced resource change with its before/after monthly cost."""

    address: str
    action: Action
    before: float | None
    after: float | None
    delta: float


@dataclass(frozen=True)
class DiffResult:
    """The full cost diff for a plan.

    Attributes:
        rows: Priced resource changes, in plan order.
        total: Sum of all priced deltas (monthly, in ``currency``).
        unpriced: ``(address, action)`` pairs without a price entry.
        currency: Currency of the priced rows.
    """

    rows: tuple[CostRow, ...]
    total: float
    unpriced: tuple[tuple[str, Action], ...]
    currency: str = "USD"


def compute_diff(changes: Sequence[ResourceChange], books: Mapping[str, PriceBook]) -> DiffResult:
    """Compute the monthly cost diff for parsed plan changes.

    Resources whose type (or type/size) has no price entry, and resources
    of unknown providers, are reported as unpriced and never guessed.

    Args:
        changes: Resource changes as returned by :func:`parse_plan`.
        books: Price books keyed by provider.

    Returns:
        The priced rows, the total monthly change and the unpriced list.
    """
    rows: list[CostRow] = []
    unpriced: list[tuple[str, Action]] = []
    total = 0.0
    currency = "USD"
    for change in changes:
        provider = provider_for(change.resource_type)
        book = books.get(provider) if provider is not None else None
        if book is None:
            unpriced.append((change.address, change.action))
            continue
        currency = book.currency
        needs_before = change.action in (Action.UPDATE, Action.DELETE, Action.REPLACE)
        needs_after = change.action in (Action.CREATE, Action.UPDATE, Action.REPLACE)
        before_entry = (
            book.lookup(change.resource_type, _extract_size(change.before))
            if needs_before
            else None
        )
        after_entry = (
            book.lookup(change.resource_type, _extract_size(change.after)) if needs_after else None
        )
        if (needs_before and before_entry is None) or (needs_after and after_entry is None):
            unpriced.append((change.address, change.action))
            continue
        before = before_entry.monthly if before_entry is not None else None
        after = after_entry.monthly if after_entry is not None else None
        delta = (after if after is not None else 0.0) - (before if before is not None else 0.0)
        rows.append(CostRow(change.address, change.action, before, after, delta))
        total += delta
    return DiffResult(
        rows=tuple(rows),
        total=total,
        unpriced=tuple(unpriced),
        currency=currency,
    )
