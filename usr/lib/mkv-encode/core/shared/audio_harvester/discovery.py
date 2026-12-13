from typing import Any

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# AUDIO PROCESSING SUBSYSTEM: AUDIO DISCOVERY & STREAM POLLING
# This utility polls audio bitstreams from state proxies, performs null-set validation,
# and logs warnings when no audio streams are detected.
# [>] EXECUTING AUDIO DISCOVERY
def discover_audio(state: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Polls audio bitstreams from the state proxy and performs null-set validation.

    Args:
        state (dict[str, Any]): The state proxy dictionary containing media stream metadata.

    Returns:
        list[dict[str, Any]]: A list of discovered audio stream dictionaries, or an empty list if none exist.
    """
    # AUDIO STREAM POLLING
    # Retrieves the list of audio streams from the state dictionary, defaulting to an empty list.
    audio_streams: list[dict[str, Any]] = state.get("audio_streams", [])

    # NULL-SET VALIDATION & WARNING LOGGING
    # Checks if the audio list is empty; if so, reports a warning status and returns an empty list.
    if not audio_streams:
        report_status(
            state="warn",
            message="Zero auditory bitstreams detected in source.",
            context=LogContext(
                component="core.shared.orchestrate_audio_extraction",
                log_path=log_path,
                silent=False,
                trace_id="orchestrator_audio_extraction",
                actor=context.get("user"),
                payload={"audio_streams_count": 0},
            ),
        )
        return []

    # DISCOVERED AUDIO RETURN
    # Returns the validated list of audio stream metadata dictionaries.
    return audio_streams
