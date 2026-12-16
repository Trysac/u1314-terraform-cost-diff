# Project record

## Objective

Terraform plan JSON to per-resource monthly cost diff using versioned public
prices, with Markdown output. The tool reads `terraform show -json` output,
matches cost-relevant resource changes against price files, and renders a
Markdown table for a pull request comment. Unknown resources are reported as
unpriced and are not guessed.

## Scope

- In scope: parsing `terraform show -json` plan JSON for `create`, `update`,
  `delete` and `replace` actions.
- In scope: bundled AWS and GCP price files with monthly amount, date and source
  per entry, plus validation of supplied price files.
- In scope: computing per-resource and total monthly cost changes, listing
  unpriced resources, and rendering Markdown.
- In scope: the CLI (`python -m terraform_cost_diff`) and the public Python API
  documented in [README.md](../README.md).
- Out of scope: calling cloud pricing APIs or fetching live prices.
- Out of scope: executing Terraform or reading state outside the supplied plan
  JSON.
- Out of scope: discounts, data transfer, usage-based components and other
  billing details not present in the price files.
- Out of scope: pricing resources without a matching price entry; those are
  listed as unpriced.
- Out of scope: provider mapping outside the `aws_` and `google_` prefixes.

## Timeline

| Date | Event |
|---|---|
| 2026 | Repository created from the factory utility template. |

## Effort metrics

Measured values only; a value that has not been measured stays "pending measurement".

| Metric | Value |
|---|---|
| Tokens (input / output) | 952158 / 94605 |
| Hours (human) | pending measurement |
| Cost (USD) | 0.4080 |

## Factory run u1314 (measured from API usage)

| Date (UTC) | Phase | Model | Batch | Input | Output | Cache write | Cache read | Cost (USD) |
|---|---|---|---|---|---|---|---|---|
| 2026-12-16 | generation | glm-5.3 | yes | 1743 | 27869 | 0 | 1920 | 0.1256 |
| 2026-12-16 | generation | glm-5.3 | yes | 2319 | 30585 | 0 | 1344 | 0.1382 |
| 2026-12-16 | fix-1 | glm-5.3 | no | 12008 | 200 | 0 | 23616 | 0.0238 |
| 2026-12-16 | audit | deepseek-v4.1-flash-1017 | no | 157219 | 26600 | 0 | 664832 | 0.0831 |
| 2026-12-16 | docs | deepseek-v4.1-flash-1017 | no | 87157 | 9351 | 0 | 0 | 0.0374 |

Total: $0.4080. Prices: huawei line, as measured by its adapter. Providers serve the current version of each model id, so the date tells which version answered; versions, launch stages and price sources per line are in the factory's model register (docs/MODELS.md).

### Run summary

| Field | Value |
|---|---|
| Configuration | config-2 |
| Generation model | glm-5.3 |
| Generation effort | low |
| Fix rounds | 1 |
| Elapsed (queue to ready) | 1243.6 min |

| Round | Gate results |
|---|---|
| 0 | lint failed |
| 1 | lint ok, format ok, types ok, security ok, semgrep ok, conformance ok, tests ok, docs ok, secrets ok, audit ok, osv ok |
