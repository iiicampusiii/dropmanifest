"""dropmanifest — admit content under a hard byte budget without dropping silently."""

from .core import (
    EXIT_ELIDED_ALLOWED,
    EXIT_ELIDED_STRICT,
    EXIT_OK,
    EXIT_USAGE,
    DropManifestError,
    Elision,
    Item,
    Manifest,
    assemble,
    exit_code,
)

__version__ = "1.0.0"
__all__ = [
    "assemble",
    "exit_code",
    "Item",
    "Elision",
    "Manifest",
    "DropManifestError",
    "EXIT_OK",
    "EXIT_ELIDED_ALLOWED",
    "EXIT_ELIDED_STRICT",
    "EXIT_USAGE",
    "__version__",
]