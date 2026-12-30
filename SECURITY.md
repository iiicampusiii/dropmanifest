# SECURITY

## Threat model

`dropmanifest` is a pure local library and CLI. It has no network access, no
credentials and no telemetry. The largest realistic risk is a caller passing
untrusted text, which the tool treats as opaque bytes and never executes.

## Guarantees

- No outbound traffic of any kind.
- No runtime dependencies, so nothing can be substituted at install time.
- Input is never executed, parsed as code, or written anywhere by the library.
- Invalid input raises `DropManifestError` or exits 2; it does not guess.

## Reporting

Open a GitHub issue with the reproduction and the affected file. Do not post
secrets or customer data. The project ships no credentials and needs none.

## Supported versions

The current major version only. Older releases get fixes only when a security
issue is cheap to backport.