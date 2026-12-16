# terraform-cost-diff

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Terraform plan JSON to per-resource monthly cost diff using versioned public
prices, with Markdown output.

Reviewers of Terraform plans cannot see the cost impact of a change. This tool
reads `terraform show -json` output, matches `create`, `update`, `delete` and
`replace` resource changes against versioned public price files, and renders a
per-resource monthly cost diff as a Markdown table suitable for a pull request
comment. Resources without a matching price entry are listed as unpriced and
are never guessed.

## Install

Python >= 3.10 is required. The package has no runtime dependencies.

```bash
uv sync
```

## Usage (CLI)

```bash
terraform show -json plan.out > plan.json
uv run python -m terraform_cost_diff plan.json
```

Read a plan from stdin with `-`. Override a provider's bundled price book with
`--price-file`; the option is repeatable and replaces the bundled book for that
file's provider:

```bash
uv run python -m terraform_cost_diff - < plan.json
uv run python -m terraform_cost_diff plan.json --price-file my-aws-prices.json
```

The CLI writes Markdown like this to stdout:

```markdown
## Monthly cost diff

| Resource | Action | Before | After | Change |
| --- | --- | --- | --- | --- |
| `aws_instance.web` | create | — | $7.44 | +$7.44 |

**Estimated monthly change: +$7.44**

Unpriced resources (no price entry):

- `aws_s3_bucket.data` (update)
```

## Usage (Python library)

```python
from terraform_cost_diff import compute_diff, load_bundled_prices, parse_plan, render_markdown

with open("plan.json", encoding="utf-8") as fh:
    changes = parse_plan(fh.read())

result = compute_diff(changes, load_bundled_prices())
print(render_markdown(result))
```

## Public API

Public names are exported from `terraform_cost_diff` via `__all__`:
`Action`, `CostRow`, `DiffResult`, `PriceBook`, `PriceEntry`, `ResourceChange`,
`TerraformCostDiffError`, `__version__`, `compute_diff`, `load_bundled_prices`,
`load_prices`, `main`, `parse_plan`, `provider_for`, `render_markdown`.

- `parse_plan(data)` accepts plan JSON as `str` or `bytes` and returns
  `ResourceChange` entries for actions `create`, `update`, `delete` and
  `replace`. No-op, read and unknown action sets are skipped. A `create` plus
  `delete` action set in either order is reported as `replace`.
- `compute_diff(changes, books)` returns a `DiffResult` with `rows`, `total`,
  `unpriced` and `currency`. `provider_for` maps `aws_` to `aws` and `google_`
  to `gcp`; other resource types are unpriced.
- `load_bundled_prices()` loads the packaged `aws.json` and `gcp.json` books.
  `load_prices(path)` loads and validates a price file. `PriceBook.lookup`
  tries `resource_type.size` first, then `resource_type`; the size is read from
  `instance_type` or `machine_type`.
- `render_markdown(result, *, heading="Monthly cost diff")` returns a Markdown
  document ending with a newline.

Errors raise `TerraformCostDiffError`; its stable code is
`terraform_cost_diff_error`. Messages are truncated to 200 characters. The CLI
prints one `error:` line to stderr and returns exit code `1` for that error
class, and returns `0` on success. Other exceptions are not caught by `main`.

Limits enforced by the code: plan JSON is capped at 10 MiB (`MAX_PLAN_BYTES`);
price files are capped at 1 MiB (`MAX_PRICE_FILE_BYTES`); error messages are
capped at 200 characters. The CLI option `--price-file FILE` may be repeated.
Price files require a non-empty string `provider`, a non-empty string `currency`
(default `USD`), and an `entries` object whose entries have a numeric
non-negative `monthly` and string `date` and `source`.

## How to verify

```bash
uv sync
uv run pytest
uv run python -m terraform_cost_diff tests/fixtures/aws_plan.json
uv run python -m terraform_cost_diff tests/fixtures/gcp_plan.json
```

## Price files

Prices are versioned JSON files bundled with the package under
`src/terraform_cost_diff/data/`: `aws.json` and `gcp.json`. Every entry carries
a monthly amount, the date it was captured and its public source. Bundled books
use USD. Lookup tries `resource_type.size` first (for example
`aws_instance.t3.micro`) and falls back to the bare resource type. Anything
without a price entry is listed as **unpriced** and never guessed.

## Limitations

- Estimates are monthly figures derived from public list prices; they are not a
  bill and ignore discounts, data transfer and usage-based components.
- Only resources present in the bundled or supplied price files are priced;
  everything else is reported as unpriced.
- Provider mapping covers `aws_` and `google_` resource types only.
- Price files are read from disk or the package; the tool does not fetch live
  cloud prices.

## Security

Plan JSON and price files are untrusted input. See
[docs/SECURITY.md](docs/SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
