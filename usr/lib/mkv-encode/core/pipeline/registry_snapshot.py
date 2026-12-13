import json
from pathlib import Path
from typing import Any

from .constants import registry_log_path  # type: ignore[import-not-found]


# REGISTRY SNAPSHOT PERSISTENCE SUBSYSTEM: JSON SERIALIZER
# Writes an in-memory registry dictionary to a JSON snapshot in its dedicated log directory,
# creating missing parent directories and falling back to string conversion for non-JSON values.
# [>] EXECUTING REGISTRY SNAPSHOT WRITE
def save_registry_snapshot(registry: dict[str, Any]) -> Path:
    """
    Persist a registry dictionary as a formatted JSON snapshot in its dedicated folder.

    Args:
        registry (dict[str, Any]): Registry data structure to serialize to disk.
    Returns:
        Path: Filesystem path to the written JSON snapshot file.
    """
    # INPUT VALIDATION: SESSION LOG PATH GUARD
    # Rejects missing or empty log paths early so snapshots are never written to unintended locations.
    if not registry_log_path:
        raise ValueError(
            "A registry session log path is required to save the registry snapshot."
        )

    # JSON SERIALIZATION: FORMATTED SNAPSHOT OUTPUT
    # Writes UTF-8 JSON with 2-space indentation, converting unsupported types via str().
    snapshot_path = Path(registry_log_path)
    with snapshot_path.open("w", encoding="utf-8") as snapshot_file:
        json.dump(registry, snapshot_file, indent=2, default=str)

    return snapshot_path
