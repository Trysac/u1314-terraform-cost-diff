"""Loading and lookup of versioned public price files."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

from .errors import MAX_MESSAGE_LENGTH, TerraformCostDiffError

#: Maximum accepted price file size (1 MiB).
MAX_PRICE_FILE_BYTES = 1024 * 1024

#: Bundled price files, one per provider, shipped with the package.
_BUNDLED_FILES = ("aws.json", "gcp.json")


@dataclass(frozen=True)
class PriceEntry:
    """A single monthly price with provenance.

    Attributes:
        monthly: Estimated monthly cost in the book's currency.
        date: Date the price was captured (``YYYY-MM-DD``).
        source: Human-readable public source of the price.
    """

    monthly: float
    date: str
    source: str


@dataclass(frozen=True)
class PriceBook:
    """Prices for one provider, keyed by ``resource_type`` or ``type.size``."""

    provider: str
    currency: str
    entries: Mapping[str, PriceEntry]

    def lookup(self, resource_type: str, size: str | None) -> PriceEntry | None:
        """Return the price entry for a resource, or ``None`` if unpriced.

        The full key ``resource_type.size`` is tried first; the bare
        ``resource_type`` is used as a fallback.
        """
        if size:
            entry = self.entries.get(f"{resource_type}.{size}")
            if entry is not None:
                return entry
        return self.entries.get(resource_type)


def _book_from_object(root: object) -> PriceBook:
    if not isinstance(root, dict):
        raise TerraformCostDiffError("price file must be a JSON object")
    provider = root.get("provider")
    currency = root.get("currency", "USD")
    entries_raw = root.get("entries")
    if not isinstance(provider, str) or not provider:
        raise TerraformCostDiffError("price file needs a non-empty string 'provider'")
    if not isinstance(currency, str) or not currency:
        raise TerraformCostDiffError("price file 'currency' must be a non-empty string")
    if not isinstance(entries_raw, dict):
        raise TerraformCostDiffError("price file 'entries' must be an object")
    entries: dict[str, PriceEntry] = {}
    for key, raw in entries_raw.items():
        if not isinstance(key, str) or not isinstance(raw, dict):
            raise TerraformCostDiffError("each price entry must be an object keyed by name")
        monthly_raw = raw.get("monthly")
        date = raw.get("date")
        source = raw.get("source")
        if isinstance(monthly_raw, bool) or not isinstance(monthly_raw, (int, float)):
            raise TerraformCostDiffError(
                f"price entry '{key[:MAX_MESSAGE_LENGTH]}' needs a numeric 'monthly'"
            )
        if not isinstance(date, str) or not isinstance(source, str):
            raise TerraformCostDiffError(
                f"price entry '{key[:MAX_MESSAGE_LENGTH]}' needs 'date' and 'source'"
            )
        monthly = float(monthly_raw)
        if monthly < 0:
            raise TerraformCostDiffError(
                f"price entry '{key[:MAX_MESSAGE_LENGTH]}' must not be negative"
            )
        entries[key] = PriceEntry(monthly=monthly, date=date, source=source)
    return PriceBook(provider=provider, currency=currency, entries=entries)


def load_prices(path: str | Path) -> PriceBook:
    """Load and validate a price file from disk.

    Raises:
        TerraformCostDiffError: If the file cannot be read, is too large,
            is not valid JSON, or does not match the price file schema.
    """
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise TerraformCostDiffError(f"cannot read price file: {exc}") from exc
    if len(raw) > MAX_PRICE_FILE_BYTES:
        raise TerraformCostDiffError(f"price file exceeds the {MAX_PRICE_FILE_BYTES}-byte limit")
    try:
        root: object = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise TerraformCostDiffError(
            f"invalid price file JSON: {str(exc)[:MAX_MESSAGE_LENGTH]}"
        ) from exc
    return _book_from_object(root)


def load_bundled_prices() -> dict[str, PriceBook]:
    """Load the price files bundled with the package, keyed by provider."""
    books: dict[str, PriceBook] = {}
    for name in _BUNDLED_FILES:
        ref = resources.files("terraform_cost_diff").joinpath("data", name)
        with resources.as_file(ref) as path:
            book = load_prices(path)
        books[book.provider] = book
    return books
