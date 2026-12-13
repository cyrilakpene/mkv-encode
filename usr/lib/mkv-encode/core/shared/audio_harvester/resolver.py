from typing import Any


# AUDIO PROCESSING SUBSYSTEM: SELECTION RESOLUTION & TRACK NORMALIZATION
# This utility normalizes ingress selections, handles multi-type collections, and resolves
# selected identifiers back to their original audio track dictionaries.
# [>] EXECUTING SELECTION RESOLUTION
def resolve_selections(
    selected_indices: list[int] | int | None, audio_streams: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Normalizes ingress collections and resolves selections back to original track dictionaries.

    Args:
        selected_indices (list[int] | int | None): The selected track indices, list of indices/dicts, or None.
        audio_streams (list[dict[str, Any]]): The available list of audio stream dictionaries.

    Returns:
        list[dict[str, Any]]: A resolved list of audio track dictionaries matching the selections.
    """
    # NULL-SET VALIDATION & EARLY EXIT
    # Returns an empty list if no selected tracks are provided.
    if not selected_indices:
        return []

    # INGRESS NORMALIZATION
    # Normalizes single scalar selections into a list container for uniform iteration.
    selections = (
        selected_indices if isinstance(selected_indices, list) else [selected_indices]
    )

    # TRACK RESOLUTION & MAPPING LOOP
    # Iterates through selections, matching indices against available audio streams.
    resolved_tracks: list[dict[str, Any]] = []
    for item in selections:
        track = (
            item
            if isinstance(item, dict)
            else next((s for s in audio_streams if s["index"] == item), None)
        )
        if track:
            resolved_tracks.append(track)

    # RESOLVED TRACKS RETURN
    # Returns the finalized list of resolved audio track dictionaries.
    return resolved_tracks
