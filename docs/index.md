# terraform-cost-diff

Terraform plan JSON to per-resource monthly cost diff using versioned public
prices, with Markdown output.

Reviewers of Terraform plans cannot see the cost impact of a change.
`terraform-cost-diff` reads `terraform show -json` output and prints a
per-resource monthly cost diff using a versioned public price file, ready to
paste into a pull request comment.

## What it does

- Parses **create**, **update**, **delete** and **replace** actions from plan
  JSON (no-op and read changes are ignored).
- Matches each change against versioned public price files (AWS and GCP are
  bundled); every price entry carries its capture date and public source.
- Lists unknown resources as **unpriced** — never guesses a price.
- Prints Markdown suitable for a pull request comment.

## Quick start

```bash
terraform show -json plan.out > plan.json
python -m terraform_cost_diff plan.json
```

Python library:

```python
from terraform_cost_diff import compute_diff, load_bundled_prices, parse_plan, render_markdown

changes = parse_plan(open("plan.json", encoding="utf-8").read())
print(render_markdown(compute_diff(changes, load_bundled_prices())))
```

## Documentation

- [Price file format](price-files.md)
- [Architecture](ARCHITECTURE.md)
- [Testing](TESTING.md)
- [Security](SECURITY.md)

## License

MIT.
