# Price files

`terraform-cost-diff` estimates monthly costs from small, versioned JSON price
files bundled with the package (`src/terraform_cost_diff/data/`). One file is
loaded per provider; the bundled files cover AWS (`aws.json`) and GCP
(`gcp.json`).

## Schema

```json
{
  "provider": "aws",
  "currency": "USD",
  "entries": {
    "aws_instance.t3.micro": {
      "monthly": 7.44,
      "date": "2025-01-15",
      "source": "AWS public EC2 on-demand pricing (Linux, us-east-1)"
    }
  }
}
```

- `provider` — price-book key; resources are mapped to it by their Terraform
  type prefix (`aws_` → `aws`, `google_` → `gcp`).
- `currency` — currency of every `monthly` amount in the book.
- `entries` — price entries keyed by `resource_type.size` (for example
  `aws_instance.t3.micro`) or by the bare `resource_type` when the size is
  irrelevant (for example `aws_nat_gateway`).
- Each entry carries `monthly` (non-negative), `date` (`YYYY-MM-DD`) and
  `source` (the public source the price came from).

## Lookup and unpriced resources

For every cost-relevant change the tool derives a size from the resource's
`instance_type` or `machine_type` attribute and looks up `type.size` first,
then the bare type. If neither matches — or the provider has no book — the
resource is listed as **unpriced** in the Markdown output and excluded from
the total. Prices are never guessed.

## Overriding prices

`--price-file FILE` (repeatable) loads an extra book and replaces the bundled
book of its provider, so a project can pin its own prices. The same schema and
limits apply (files are capped at 1 MiB and fully validated).
