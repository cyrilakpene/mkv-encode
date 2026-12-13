from typing import Any

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# SUBTITLE PROCESSING SUBSYSTEM: SUBTITLE DISCOVERY & STREAM POLLING
# This utility polls subtitle bitstreams from state proxies, performs null-set validation,
# and logs warnings when no subtitle streams are detected.
# [>] EXECUTING SUBTITLE DISCOVERY
def discover_subtitles(state: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Polls subtitle bitstreams from the state proxy and performs null-set validation.

    Args:
        state (dict[str, Any]): The state proxy dictionary containing media stream metadata.

    Returns:
        list[dict[str, Any]]: A list of discovered subtitle stream dictionaries, or an empty list if none exist.
    """
    # SUBTITLE STREAM POLLING
    # Retrieves the list of subtitle streams from the state dictionary, defaulting to an empty list.
    subtitles: list[dict[str, Any]] = state.get("subtitle_streams", [])

    # NULL-SET VALIDATION & WARNING LOGGING
    # Checks if the subtitle list is empty; if so, reports a warning status and returns an empty list.
    if not subtitles:
        report_status(
            state="warn",
            message="Subtitle discovery warning: Zero subtitle bitstreams detected in the media source.",
            context=LogContext(
                component="core.shared.orchestrator_subtitle_harvest",
                log_path=log_path,
                silent=False,
                trace_id="orchestrator_subtitle_harvest",
                actor=context.get("user"),
                payload={"subtitles_count": 0},
            ),
        )
        return []

    # DISCOVERED SUBTITLES RETURN
    # Returns the validated list of subtitle stream metadata dictionaries.
    return subtitles
