# ROADMAP

## Shipped

- Whole-item admission under a UTF-8 byte budget.
- Deterministic order: priority descending, then input order.
- Manifest with id, bytes and reason for every elision.
- `--marker` omission notice when it fits the remaining budget.
- Exit codes 0 / 3 / 4 / 2.
- Stdlib-only Python library and CLI.
- 28 tests covering admission, accounting, markers, limits and CLI contracts.

## Next, not built yet

- Streaming input for item lists larger than memory (JSONL instead of one array).
- A pluggable counter so a caller can supply a token counter instead of bytes.
- Multiple budgets per assembly, exposed as an explicit loop in the library.
- Localised marker text, behind a caller-supplied template.
- A `--check` mode that reads a manifest and verifies a payload against it.

## Deliberately not planned

- Content compression, summarisation or truncation.
- Any network call, telemetry or runtime dependency.
- Deciding which items are important.