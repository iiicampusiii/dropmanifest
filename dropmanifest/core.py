"""Core admission logic for dropmanifest.

The tool never alters or truncates text. It decides what fits inside a hard byte
budget and records everything that did not, so a partial payload cannot look complete.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Sequence

DEFAULT_SEPARATOR = "\n\n"
MARKER_ID = "__dropmanifest_marker__"
REASON_BUDGET = "budget_exhausted"
REASON_LIMIT = "item_over_limit"
REASON_EMPTY = "empty"

EXIT_OK = 0
EXIT_ELIDED_ALLOWED = 3
EXIT_ELIDED_STRICT = 4
EXIT_USAGE = 2


class DropManifestError(ValueError):
    """Invalid input."""


@dataclass(frozen=True)
class Item:
    id: str
    text: str
    priority: int = 0


@dataclass(frozen=True)
class Elision:
    id: str
    bytes: int
    reason: str

    def to_dict(self) -> dict:
        return {"id": self.id, "bytes": self.bytes, "reason": self.reason}


@dataclass
class Manifest:
    budget_bytes: int
    used_bytes: int
    max_item_bytes: object
    separator: str
    included: list = field(default_factory=list)
    elided: list = field(default_factory=list)
    marker: object = None

    @property
    def complete(self) -> bool:
        return not self.elided

    def to_dict(self) -> dict:
        return {
            "budget_bytes": self.budget_bytes,
            "used_bytes": self.used_bytes,
            "remaining_bytes": self.budget_bytes - self.used_bytes,
            "max_item_bytes": self.max_item_bytes,
            "separator": self.separator,
            "included_count": len(self.included),
            "elided_count": len(self.elided),
            "complete": self.complete,
            "included": self.included,
            "elided": [e.to_dict() for e in self.elided],
            "marker": self.marker,
        }


def exit_code(manifest: Manifest, allow_elide: bool = False) -> int:
    if manifest.complete:
        return EXIT_OK
    return EXIT_ELIDED_ALLOWED if allow_elide else EXIT_ELIDED_STRICT


def _as_items(items: Iterable) -> list:
    out = []
    for index, item in enumerate(items):
        if isinstance(item, Item):
            out.append(item)
            continue
        if isinstance(item, dict):
            if "id" not in item or "text" not in item:
                raise DropManifestError(f"item {index} needs 'id' and 'text'")
            text = item["text"]
            if not isinstance(text, str):
                raise DropManifestError(f"item {index} text must be a string")
            priority = item.get("priority", 0)
            if isinstance(priority, bool) or not isinstance(priority, int):
                raise DropManifestError(f"item {index} priority must be an integer")
            out.append(Item(id=str(item["id"]), text=text, priority=priority))
            continue
        raise DropManifestError(
            f"item {index} must be an Item or a mapping, got {type(item).__name__}"
        )
    return out


def assemble(
    items: Iterable,
    budget_bytes: int,
    max_item_bytes: int | None = None,
    separator: str = DEFAULT_SEPARATOR,
    marker: bool = False,
) -> tuple[str, Manifest]:
    """Admit whole items under a byte budget and return (payload, manifest)."""

    if isinstance(budget_bytes, bool) or not isinstance(budget_bytes, int) or budget_bytes <= 0:
        raise DropManifestError("budget_bytes must be a positive integer")
    if max_item_bytes is not None and (
        isinstance(max_item_bytes, bool)
        or not isinstance(max_item_bytes, int)
        or max_item_bytes <= 0
    ):
        raise DropManifestError("max_item_bytes must be a positive integer or None")
    if not isinstance(separator, str):
        raise DropManifestError("separator must be a string")

    seq = _as_items(items)
    ids = [item.id for item in seq]
    if len(set(ids)) != len(ids):
        raise DropManifestError("duplicate item id")
    if marker and MARKER_ID in ids:
        raise DropManifestError(f"item id {MARKER_ID!r} collides with the reserved marker id")

    ordered = sorted(enumerate(seq), key=lambda pair: (-pair[1].priority, pair[0]))
    texts = {item.id: item.text for item in seq}

    included: list = []
    included_texts: list = []
    elided: list = []
    used = 0
    sep_bytes = len(separator.encode("utf-8"))

    for _, item in ordered:
        size = len(item.text.encode("utf-8"))
        if size == 0:
            elided.append(Elision(item.id, 0, REASON_EMPTY))
            continue
        if max_item_bytes is not None and size > max_item_bytes:
            elided.append(Elision(item.id, size, REASON_LIMIT))
            continue
        prefix = sep_bytes if included else 0
        if used + prefix + size <= budget_bytes:
            included.append({"id": item.id, "bytes": size, "priority": item.priority})
            included_texts.append(item.text)
            used += prefix + size
        else:
            elided.append(Elision(item.id, size, REASON_BUDGET))

    marker_text = None
    if marker and elided:
        omitted = sum(e.bytes for e in elided)
        body = ", ".join(e.id for e in elided)
        candidate = (
            f"[dropmanifest] {len(elided)} item(s) elided, {omitted} bytes omitted: {body}"
        )
        candidate_bytes = len(candidate.encode("utf-8"))
        prefix = sep_bytes if included else 0
        if used + prefix + candidate_bytes <= budget_bytes:
            marker_text = candidate
            included.append({"id": MARKER_ID, "bytes": candidate_bytes, "priority": 0})
            included_texts.append(marker_text)
            used += prefix + candidate_bytes

    payload = separator.join(included_texts)
    manifest = Manifest(
        budget_bytes=budget_bytes,
        used_bytes=used,
        max_item_bytes=max_item_bytes,
        separator=separator,
        included=included,
        elided=elided,
        marker=marker_text,
    )
    return payload, manifest