# dropmanifest

Admit whole items under a hard byte budget with a complete manifest, and refuse to
report success when anything was left out.

## Problem

When content exceeds a cap it is dropped or truncated with no marker and no error,
so the run completes "successfully" on a partial payload. Three public reports say
exactly that:

- [NousResearch/hermes-agent#175108](https://github.com/NousResearch/hermes-agent/issues/175108) — "Eliminating **all verified silent drops & destructive pre-caps** behind a single zero-silent-degradation contract."
- [n8n-io/n8n#37840](https://github.com/n8n-io/n8n/issues/37840) — "No error is raised anywhere — the execution completes successfully."
- [anthropics/claude-code#95127](https://github.com/anthropics/claude-code/issues/95127) — "WebFetch truncation is invisible to the model — absent from the tool description, unmarked in the result"

The failure is not a missing compression algorithm. It is that a partial payload
and a complete one look the same from the outside.

## What it does

`dropmanifest` takes a list of text items and a byte budget, admits whole items,
and returns the payload plus a manifest of every inclusion and every omission with
its reason. It never truncates, shortens or rewrites text.

| Need | Behaviour |
|---|---|
| Hard limit | Budget is UTF-8 bytes, not characters, so multibyte text costs what it costs. |
| Auditable omissions | Every dropped item is recorded with its id, byte size and reason (`budget_exhausted`, `item_over_limit`, `empty`). |
| No silent truncation | The tool does not truncate. Partial content must be produced and labelled by the caller. |
| Visible partiality | `--marker` appends one notice naming the elided ids and total omitted bytes, when the budget still has room. |
| Non-zero on partial | Exit 4 when anything was elided (default), 3 when `--allow-elide`, 0 when complete, 2 on bad input. |
| Deterministic | Priority descending then input order; same input gives the same payload and manifest. |

## Install

No install, no dependencies. Python 3.9+ standard library only.

```sh
cd dropmanifest
python3 -m dropmanifest pack --budget 1000 < items.json
```

`items.json` is a JSON array of `{"id": "...", "text": "..."}` objects, optionally
`{"id": "...", "text": "...", "priority": 10}`.

## Verify

```sh
python3 -m unittest discover -s tests -v
```

28 tests, all passing, exit 0. The suite covers admission order, byte accounting
against multibyte text, per-item ceilings, empty items, duplicate ids, the marker,
input immutability, determinism, and every CLI exit code.

## Examples

Complete payload, exit 0:

```sh
printf '%s' '[{"id":"a","text":"hello"},{"id":"b","text":"world"}]' \
  | python3 -m dropmanifest pack --budget 1000
```

Partial payload, exit 4 and a manifest entry:

```sh
printf '%s' '[{"id":"big","text":"0123456789"}]' \
  | python3 -m dropmanifest pack --budget 5
```

With an omission notice when it fits:

```sh
printf '%s' '[{"id":"a","text":"1234567890"},{"id":"b","text":"ok"}]' \
  | python3 -m dropmanifest pack --budget 200 --max-item 5 --marker
```

Exit codes: `0` complete, `3` elided but allowed, `4` elided and strict, `2` bad input.

## What it does not do

- It does not compress, summarise or truncate content.
- It does not count tokens; it counts bytes, which is what it can verify.
- It has no network, no API, no telemetry and no runtime dependencies.
- It is not a context window and it does not decide what is important.
- It cannot recover content that was dropped upstream.

## License

MIT. See [LICENSE](LICENSE).

iiicamposiii