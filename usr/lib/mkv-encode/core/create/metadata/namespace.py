from typing import Any

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: NAMESPACE STABILIZATION & RECOVERY
# This utility ensures namespace keys exist within registry dictionaries, initializing them
# with default structures and reporting telemetry recovery when missing.
# [>] EXECUTING NAMESPACE STABILIZATION
def stabilize_namespace(
    registry: dict[str, Any],
    key: str,
    default_structure: dict[str, Any] | None = None,
) -> None:
    """
    Ensures a namespace exists in the target registry, initializing it with a default structure if missing.

    Args:
        registry (dict[str, Any]): The target registry dictionary to stabilize.
        key (str): The namespace key to verify or initialize.
        default_structure (dict[str, Any] | None): The default structure to assign if missing, or None for an empty dictionary.

    Returns:
        None
    """
    # NAMESPACE VALIDATION
    # Checks if the target key is absent or null within the registry dictionary.
    if key not in registry or registry[key] is None:
        # NAMESPACE INITIALIZATION & RECOVERY REPORTING
        # Assigns the default structure (or an empty dictionary) to the key and logs the recovery event in silent mode.
        registry[key] = default_structure if default_structure is not None else {}
        report_status(
            state="info",
            message=f"Registry recovery complete: Initialized missing namespace key {key!r} with default structure.",
            context=LogContext(
                component="core.create.metadata",
                log_path=log_path,
                silent=True,
                trace_id="metadata",
                actor=context.get("user"),
                payload={"namespace_key": key},
            ),
        )
