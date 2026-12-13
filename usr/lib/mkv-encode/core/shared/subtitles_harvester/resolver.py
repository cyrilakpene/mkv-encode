from typing import Any


# SUBTITLE PROCESSING SUBSYSTEM: SELECTION RESOLUTION & TRACK NORMALIZATION
# This utility normalizes ingress selections, handles multi-type collections, and resolves
# selected identifiers back to their original subtitle track dictionaries.
# [>] EXECUTING SELECTION RESOLUTION
def resolve_selections(
    selected_tracks: list[int] | int | None, subtitles: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Normalizes ingress collections and resolves selections back to original track dictionaries.

    Args:
        selected_tracks (list[int] | int | None): The selected track indices, list of indices/dicts, or None.
        subtitles (list[dict[str, Any]]): The available list of subtitle stream dictionaries.

    Returns:
        list[dict[str, Any]]: A resolved list of subtitle track dictionaries matching the selections.
    """
    # NULL-SET VALIDATION & EARLY EXIT
    # Returns an empty list if no selected tracks are provided.
    if not selected_tracks:
        return []

    # INGRESS NORMALIZATION
    # Normalizes single scalar selections into a list container for uniform iteration.
    selections = (
        selected_tracks if isinstance(selected_tracks, list) else [selected_tracks]
    )

    # TRACK RESOLUTION & MAPPING LOOP
    # Iterates through selections, matching indices against available subtitle streams.
    resolved_tracks: list[dict[str, Any]] = []
    for item in selections:
        track = (
            item
            if isinstance(item, dict)
            else next((s for s in subtitles if s["index"] == item), None)
        )
        if track:
            resolved_tracks.append(track)

    # RESOLVED TRACKS RETURN
    # Returns the finalized list of resolved subtitle track dictionaries.
    return resolved_tracks
