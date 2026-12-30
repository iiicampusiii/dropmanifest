# dropmanifest

**About text:** Admit whole items under a hard byte budget with a complete manifest and a non-zero exit when anything was elided. Stdlib-only Python library and CLI; silent drops are impossible by construction.

**Description:** Assemble content under a hard byte budget with a full manifest of what was included and what was elided, and exit non-zero when anything was dropped. Stdlib-only, no network.

**Topics:** silent-failure, truncation, cli, python, stdlib, byte-budget, manifest, tooling

**Pain targeted:** A run that finishes with a partial payload reports success, and truncation or dropping is invisible to the model or the operator.