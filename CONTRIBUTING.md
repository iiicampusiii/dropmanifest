# CONTRIBUTING

## Ground rules

- One problem per change. Keep the diff small and the intent obvious.
- No secrets, tokens, emails, private paths or chat ids in any file, including tests and fixtures.
- All user-facing text is English. No other language in code, docs or committed assets.
- Every new behaviour comes with a test that asserts the property, not just the exit code.
- If a test name claims a property, the test must fail when that property is removed.

## Development

```sh
python3 -m unittest discover -s tests -v
```

The suite must be green before a pull request. Python 3.9+ and the standard library
are the only requirements.

## Pull requests

1. Branch from `main`.
2. Add or update tests and, if a public claim changes, the README or DESIGN.md.
3. Run the full suite and confirm the exit code is 0.
4. Describe the failure the change fixes and how the test proves it.

## Style

- Pure functions in `dropmanifest/core.py`; side effects only in `dropmanifest/cli.py`.
- No network, no third-party imports, no global mutable state.
- Raise `DropManifestError` for invalid input; never silently coerce it.