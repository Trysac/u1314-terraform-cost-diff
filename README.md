# terraform-cost-diff

[![PyPI version](https://img.shields.io/pypi/v/trysac-terraform-cost-diff)](https://pypi.org/project/trysac-terraform-cost-diff/)
[![License: MIT](https://img.shields.io/pypi/l/trysac-terraform-cost-diff)](LICENSE)
[![CI](https://github.com/Trysac/u1314-terraform-cost-diff/actions/workflows/ci.yml/badge.svg)](https://github.com/Trysac/u1314-terraform-cost-diff/actions/workflows/ci.yml)

Terraform plan JSON to per-resource monthly cost diff using versioned public prices, with Markdown output

## Problem

Describe in two or three sentences the concrete problem this utility solves, who hits it, and what
they do today without it. Replace this paragraph when the first real feature lands.

## Install

```sh
pip install trysac-terraform-cost-diff
# or
uv add trysac-terraform-cost-diff
```

Requires Python 3.11 or newer. No runtime dependencies.

## Usage

```python
import terraform_cost_diff

# normalize() trims surrounding whitespace and lower-cases the text.
print(terraform_cost_diff.normalize("  Hello World "))  # -> "hello world"

# Blank input is rejected explicitly instead of returning an empty string.
try:
    terraform_cost_diff.normalize("   ")
except ValueError as exc:
    print(f"rejected: {exc}")
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md) and [decisions](docs/decisions/)
- [Testing](docs/TESTING.md) and [security](docs/SECURITY.md)
- [Project record](docs/PROJECT.md) and [stack](docs/STACK.md)
- [Changelog](CHANGELOG.md) and [contributing guide](CONTRIBUTING.md)

## License

[MIT](LICENSE) (c) 2026 Miguel Gomez
