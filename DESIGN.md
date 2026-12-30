# DESIGN — dropmanifest

## What it does

`dropmanifest` admits a list of text items into a hard byte budget and returns a
manifest of exactly what was included, what was left out, and why.

- Budget is measured in UTF-8 bytes, never characters.
- Items are admitted in a deterministic order (priority descending, then input order).
- A payload is assembled only from whole items. The tool never truncates, shortens,
  summarises or rewrites text.
- Everything that does not fit is recorded with its id, its byte size and a reason.
- With `--marker`, one explicit notice is appended to the payload naming every
  elided id and the total omitted bytes, when the budget still has room for it.
- Exit status is non-zero whenever anything was elided, so a pipeline cannot treat
  a partial payload as a complete one.

CLI: `python3 -m dropmanifest pack --budget N --json items.json`
Exit codes: 0 complete, 3 elided but allowed, 4 elided and strict (default), 2 bad input.

## What it explicitly does NOT do

- It does not compress, summarise or truncate any content. Partial content must be
  produced by the caller, deliberately, and labelled by the caller.
- It does not count tokens. It counts bytes, which is the only thing it can verify
  without a model or a tokenizer.
- It has no network, no API, no telemetry and no runtime dependencies (stdlib only).
- It is not a context window and it does not decide what is important. It only makes
  the admission decision auditable.

## Why this is an honest fix

The reported failure is not "we lack a compression algorithm". It is that a run
finishes with a partial payload and reports success: "No error is raised anywhere
— the execution completes successfully", and "truncation is invisible to the
model — unmarked in the result". A tool that cannot fix the upstream cap can still
make the partiality machine-readable and non-negotiable: every omission is listed,
and the exit status refuses to claim success.

## Limits, stated up front

- It cannot recover content that was dropped upstream. It only guarantees that what
  it hands on is fully accounted for.
- One byte budget per assembly. Multi-budget assembly is a caller loop, by design.
- Marker text is a fixed English string; it is not localised and it is not a substitute
  for a structured log.