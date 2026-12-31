# Clay Graph Extension Registry (`clay-registry`)

[![Validate Registry](https://github.com/claygraph/clay-registry/actions/workflows/validate.yml/badge.svg)](https://github.com/claygraph/clay-registry/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Public catalog of official and community C++20 extensions for Clay Graph (Host ABI 1.0). Clay Graph's Discover UI and MCP commands consume [`index.json`](index.json) directly.

## Submitting a Community Extension

1. Fork this repository.
2. Add `packages/<your-github-handle>/<plugin-name>.json` with `"trustTier": "community"`.
3. Run `python3 scripts/build_index.py` to refresh `index.json`.
4. Open a pull request — GitHub Actions validates schema, package IDs, and index freshness automatically.
