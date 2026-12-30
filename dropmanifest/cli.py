"""Command line interface for dropmanifest."""

from __future__ import annotations

import argparse
import json
import sys

from .core import (
    EXIT_USAGE,
    DropManifestError,
    assemble,
    exit_code,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dropmanifest",
        description=(
            "Admit whole items under a hard byte budget, print the payload and a full "
            "manifest, and exit non-zero when anything was elided."
        ),
    )
    parser.add_argument("--version", action="version", version="dropmanifest 1.0.0")
    sub = parser.add_subparsers(dest="command", required=True)
    pack = sub.add_parser("pack", help="assemble items under a budget")
    pack.add_argument("--budget", type=int, required=True, help="total budget in UTF-8 bytes")
    pack.add_argument("--max-item", type=int, default=None, help="per-item ceiling in bytes")
    pack.add_argument("--sep", default="\n\n", help="separator between included items")
    pack.add_argument("--json", dest="json_path", default=None, help="items JSON file (default: stdin)")
    pack.add_argument("--allow-elide", action="store_true", help="exit 3 instead of 4 when elided")
    pack.add_argument("--marker", action="store_true", help="append an omission notice when it fits")
    return parser


def load_items(path: str | None):
    if path:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    else:
        data = json.load(sys.stdin)
    if not isinstance(data, list):
        raise DropManifestError("input must be a JSON array of {id,text} objects")
    return data


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        items = load_items(args.json_path)
        payload, manifest = assemble(
            items,
            args.budget,
            max_item_bytes=args.max_item,
            separator=args.sep,
            marker=args.marker,
        )
    except DropManifestError as exc:
        print(f"dropmanifest: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except json.JSONDecodeError as exc:
        print(f"dropmanifest: invalid JSON: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except OSError as exc:
        print(f"dropmanifest: {exc}", file=sys.stderr)
        return EXIT_USAGE
    json.dump(
        {"payload": payload, "manifest": manifest.to_dict()},
        sys.stdout,
        ensure_ascii=False,
        indent=2,
    )
    sys.stdout.write("\n")
    return exit_code(manifest, args.allow_elide)


if __name__ == "__main__":
    sys.exit(main())