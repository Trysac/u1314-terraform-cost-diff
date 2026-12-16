"""Tests for terraform_cost_diff.prices."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from terraform_cost_diff import PriceBook, TerraformCostDiffError, load_bundled_prices, load_prices
from terraform_cost_diff.prices import MAX_PRICE_FILE_BYTES


def test_bundled_books_load() -> None:
    books = load_bundled_prices()
    assert set(books) == {"aws", "gcp"}
    assert books["aws"].currency == "USD"
    assert books["gcp"].currency == "USD"


def test_lookup_full_key_carries_date_and_source() -> None:
    books = load_bundled_prices()
    entry = books["aws"].lookup("aws_instance", "t3.micro")
    assert entry is not None
    assert entry.monthly == 7.44
    assert entry.date == "2025-01-15"
    assert "AWS" in entry.source


def test_lookup_bare_type_fallback() -> None:
    books = load_bundled_prices()
    assert books["aws"].lookup("aws_nat_gateway", None) is not None
    assert books["aws"].lookup("aws_nat_gateway", "") is not None
    assert books["gcp"].lookup("google_storage_bucket", None) is not None


def test_lookup_missing_returns_none() -> None:
    books = load_bundled_prices()
    assert books["aws"].lookup("aws_s3_bucket", None) is None
    assert books["aws"].lookup("aws_instance", "t3.nano") is None
    assert books["gcp"].lookup("google_compute_instance", "e2-standard-4") is None


def test_load_prices_from_file(tmp_path: Path) -> None:
    path = tmp_path / "prices.json"
    path.write_text(
        json.dumps(
            {
                "provider": "azure",
                "currency": "EUR",
                "entries": {
                    "azurerm_virtual_machine": {
                        "monthly": 10,
                        "date": "2025-01-15",
                        "source": "public list price",
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    book = load_prices(path)
    assert isinstance(book, PriceBook)
    assert book.provider == "azure"
    assert book.currency == "EUR"
    entry = book.lookup("azurerm_virtual_machine", None)
    assert entry is not None
    assert entry.monthly == 10.0


def test_load_prices_missing_file(tmp_path: Path) -> None:
    with pytest.raises(TerraformCostDiffError, match="cannot read"):
        load_prices(tmp_path / "missing.json")


def test_load_prices_not_an_object(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(TerraformCostDiffError, match="JSON object"):
        load_prices(path)


@pytest.mark.parametrize(
    "case",
    [
        {"entries": {}},
        {"provider": "", "entries": {}},
        {"provider": "x", "currency": "", "entries": {}},
        {"provider": "x", "entries": []},
        {"provider": "x", "entries": {"a": 1}},
        {"provider": "x", "entries": {"a": {"monthly": 1}}},
        {"provider": "x", "entries": {"a": {"monthly": 1, "date": "2025-01-15"}}},
        {"provider": "x", "entries": {"a": {"monthly": -1, "date": "d", "source": "s"}}},
        {"provider": "x", "entries": {"a": {"monthly": "1", "date": "d", "source": "s"}}},
        {"provider": "x", "entries": {"a": {"monthly": True, "date": "d", "source": "s"}}},
    ],
)
def test_load_prices_schema_errors(tmp_path: Path, case: dict[str, object]) -> None:
    path = tmp_path / "case.json"
    path.write_text(json.dumps(case), encoding="utf-8")
    with pytest.raises(TerraformCostDiffError):
        load_prices(path)


def test_load_prices_invalid_json(tmp_path: Path) -> None:
    path = tmp_path / "invalid.json"
    path.write_text("{oops", encoding="utf-8")
    with pytest.raises(TerraformCostDiffError, match="invalid price file"):
        load_prices(path)


def test_load_prices_size_limit(tmp_path: Path) -> None:
    path = tmp_path / "big.json"
    path.write_bytes(b" " * (MAX_PRICE_FILE_BYTES + 1))
    with pytest.raises(TerraformCostDiffError, match="exceeds"):
        load_prices(path)
