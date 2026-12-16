# Bundle versioned JSON price files instead of calling pricing APIs

Status: accepted (generated, pending human review)

## Context

The tool must produce reproducible per-resource monthly cost estimates from a Terraform plan without network access in tests or CI, and must never guess a price for a resource it does not know.

## Decision

Ship small versioned JSON price files (one per provider) inside the package, loaded via importlib.resources. Each entry carries a monthly USD amount, the date it was captured and its public source. Lookup tries `type.size` first, then the bare resource type; anything else is reported as unpriced. Users can override a provider's book with `--price-file`. No runtime dependencies are added.

## Consequences

Estimates are only as fresh as the bundled files and cover a curated set of resource types; unpriced resources are listed explicitly rather than estimated. Adding or refreshing prices is a data-only change, and the offline, deterministic test suite (including exact Markdown snapshots) keeps regression risk low.
