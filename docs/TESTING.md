# Testing

## Running

```sh
uv run pytest
uv run pytest --cov=terraform_cost_diff
```

## Policy

The tests run locally with pytest against checked-in plan fixtures. They do not
call the network or a live cloud service. CLI tests use `capsys` to inspect
stdout/stderr and `monkeypatch` to replace stdin where needed. Assertions cover
observable output, return codes and raised errors.

## Tiers

No separate conformance or skip tier is present in the supplied tests. All
tests are normal pytest tests that run locally.

## Layout

- `tests/test_cli.py` covers the CLI: reading a plan from a file, reading from
  stdin with `-`, overriding a price book with `--price-file`, a missing plan
  file, invalid plan JSON, an invalid price file, and importability of
  `terraform_cost_diff.__main__`. It asserts exact Markdown rows, totals and
  unpriced entries.
- `tests/test_diff.py` covers provider mapping and diff computation. It imports
  `Action`, `ResourceChange`, `compute_diff`, `load_bundled_prices`, `parse_plan`
  and `provider_for`, and constructs resource changes with a `_change` helper.
- `tests/fixtures/aws_plan.json` and `tests/fixtures/gcp_plan.json` are the plan
  fixtures used by the CLI tests; the expected AWS output includes
  `aws_instance.web` at `$7.44` and the GCP output includes unpriced-resource
  reporting.
