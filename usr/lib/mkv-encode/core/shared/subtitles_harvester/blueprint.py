import re
from typing import Any


# SUBTITLE PROCESSING SUBSYSTEM: BLUEPRINT SYNTHESIS & HARVEST TASK GENERATION
# This utility constructs high-fidelity extraction execution blueprints and naming rules
# for targeted subtitle asset harvesting.
# [>] EXECUTING BLUEPRINT SYNTHESIS
def synthesize_blueprints(
    resolved_tracks: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Constructs high-fidelity extraction execution blueprints and naming rules.

    Args:
        resolved_tracks (list[dict[str, Any]]): A list of resolved subtitle track dictionaries.

    Returns:
        list[dict[str, Any]]: A list of compiled subtitle harvest task blueprints.
    """
    # HARVEST TASKS INITIALIZATION
    # Initializes an empty list to store generated extraction task blueprints.
    harvest_tasks: list[dict[str, Any]] = []

    # TRACK ITERATION & BLUEPRINT CONSTRUCTION LOOP
    # Iterates through resolved tracks, extracting index and format metadata to construct standardized harvest blueprints.
    for track in resolved_tracks:
        global_idx = track.get("index")
        fmt = track.get("format", "ass").lower()

        # TITLE EXTRACTION & SANITIZATION
        # Cleans unsafe filesystem characters from the title and falls back to language if the title is empty.
        raw_title = track.get("title") or ""
        clean_title = re.sub(r'[\\/*?:"<>|]', "_", raw_title).strip()
        title_segment = clean_title if clean_title else track.get("language", "und")

        harvest_tasks.append(
            {
                "type": "subtitle",
                "index": global_idx,
                "output_name": f"sub_{title_segment}_{global_idx}.{fmt}",
                "language": track.get("language", "und"),
                "title": track.get("title"),
                "is_forced": track.get("is_forced"),
                "format": track.get("format", "ass"),
                "is_sdh": track.get("is_sdh", False),
                "bitrate": track.get("bitrate"),
                "frame_rate": track.get("frame_rate"),
                "count_of_elements": track.get("count_of_elements", 0),
                "compression_mode": track.get("compression_mode", "text"),
            }
        )

    # HARVEST TASKS RETURN
    # Returns the finalized list of subtitle extraction blueprints.
    return harvest_tasks
