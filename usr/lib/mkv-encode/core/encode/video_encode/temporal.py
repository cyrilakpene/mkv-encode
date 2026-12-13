from typing import Any

from .constants import get_preview_schema, user_input, create_global_registry  # type: ignore[import-not-found]


# TEMPORAL PREVIEW SUBSYSTEM: MARKER CONFIGURATION & BOUNDARY RESOLUTION
# This utility calculates media duration bounds, prompts the operator for preview start and end timestamps
# via dynamic schemas, and synchronizes time settings into the global session registry.
# [>] EXECUTING TEMPORAL MARKER CONFIGURATION
def configure_temporal_markers(
    registry: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Calculates duration bounds and prompts the operator for preview start and end timestamps.

    Args:
        registry (dict[str, Any]): The active global state registry dictionary.

    Returns:
        tuple[dict[str, Any], dict[str, Any]]: A tuple containing the time settings dictionary and the updated state registry.
    """
    # MEDIA DURATION EXTRACTION
    # Retrieves the media duration in seconds from the vitals registry category, defaulting to zero.
    duration = registry.get("vitals", {}).get("duration", 0)

    # START-TIME TEMPORAL INGRESS
    # Retrieves the start schema based on runtime duration, acquires validated start time input, and extracts confirmed start time.
    start_schema = get_preview_schema(runtime_seconds=duration)
    start_input = user_input(schema=[start_schema], critical=True, silent=True)
    confirmed_start: int = start_input.get("start_time", 0)

    # END-TIME BOUNDARY RESOLUTION
    # Retrieves the end schema incorporating the confirmed start time as a boundary constraint and acquires end time input.
    end_schema = get_preview_schema(
        runtime_seconds=duration,
        resolved_start=confirmed_start,
    )
    end_input = user_input(schema=[end_schema], critical=True, silent=True)

    # TIME SETTINGS DICTIONARY MERGING
    # Merges start and end input dictionaries into a unified time settings dictionary.
    time_settings: dict[str, Any] = {**start_input, **end_input}

    # SESSION REGISTRY SYNCHRONIZATION
    # Synchronizes the resolved time settings into the session category of the global registry.
    _, registry = create_global_registry(
        category="session",
        registry=registry,
        **time_settings,
    )

    # TIME SETTINGS & REGISTRY RETURN
    # Returns the combined time settings dictionary and the updated registry state.
    return time_settings, registry
