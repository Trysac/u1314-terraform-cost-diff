# Security notes

## Threat model

The tool reads untrusted plan JSON and price JSON from paths or stdin. It does
not execute Terraform, call cloud APIs, or use the network.

Defended:

- Plan JSON is limited to 10 MiB (`MAX_PLAN_BYTES`) before JSON parsing; larger
  input raises `TerraformCostDiffError`.
- Price files are limited to 1 MiB (`MAX_PRICE_FILE_BYTES`).
- Plan JSON must be an object with a `resource_changes` list. Each entry must be
  an object with string `address` and `type`, a `change` object, and a string
  `actions` list. Invalid shapes raise `TerraformCostDiffError`.
- Price JSON must be an object with a non-empty string `provider`, a non-empty
  string `currency` (default `USD`), and an `entries` object. Each entry needs a
  numeric non-negative `monthly` and string `date` and `source`.
- `TerraformCostDiffError` messages are truncated to 200 characters
  (`MAX_MESSAGE_LENGTH`); the exception carries the stable code
  `terraform_cost_diff_error`.
- The CLI catches `TerraformCostDiffError`, writes one `error:` line to stderr,
  and returns `1`. File read errors are wrapped in `TerraformCostDiffError`.
- No `eval`, `exec`, shell invocation or unsafe deserialization is used.

Not defended:

- Plan and price files are not authenticated or integrity-checked. A valid but
  malicious file can produce misleading costs.
- Resource addresses and the `heading` argument are inserted into Markdown
  without escaping backticks or newlines. Do not treat the output as trusted in
  a context that interprets Markdown.
- Monetary values are Python floats; there is no fixed-point or rounding
  contract beyond display to two decimals.
- Inputs within the size limits may still be large enough to consume memory or
  CPU; there is no streaming parser or per-list count limit.
- Arbitrary exceptions other than `TerraformCostDiffError` are not caught by
  `main`.

## Publishing

The runtime code does not publish releases or handle registry credentials. No
credentials are read by the library or CLI.
