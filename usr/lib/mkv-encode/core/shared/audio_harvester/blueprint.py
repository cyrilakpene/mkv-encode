from typing import Any


# AUDIO PROCESSING SUBSYSTEM: BLUEPRINT SYNTHESIS & CONVERSION TASK GENERATION
# This utility constructs dynamic user input schemas for transcode vs. copy decisions
# and compiles final extraction execution blueprints.
# [>] EXECUTING BLUEPRINT SYNTHESIS
def synthesize_ingress_schema(
    resolved_tracks: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Constructs user input schemas to determine transcode or copy actions for each track.

    Args:
        resolved_tracks (list[dict[str, Any]]): A list of resolved audio track dictionaries.

    Returns:
        list[dict[str, Any]]: A list of dynamic input schemas.
    """
    # INITIALIZATION: INGRESS SCHEMA COLLECTION
    # Instantiates an empty list to hold the generated input field specifications for each audio track.
    ingress_schema: list[dict[str, Any]] = []

    # TRACK ITERATION & SCHEMA GENERATION
    # Loops through each resolved track to extract indices, codecs, and languages,
    # configuring smart copy/transcode defaults based on existing Opus compatibility.
    for track in resolved_tracks:
        idx = track.get("index")
        current_codec = str(track.get("codec", "")).lower()
        is_opus = current_codec in ["opus", "libopus"]
        lang = track.get("language", "und").upper()

        ingress_schema.append(
            {
                "key": f"action_{idx}",
                "label": f"Track {idx} ({lang}): [o]pus 256k or [c]opy?",
                "cast": "str",
                "default": "c" if is_opus else "o",
            }
        )
    return ingress_schema


# AUDIO PROCESSING SUBSYSTEM: BLUEPRINT SYNTHESIS & CONVERSION TASK GENERATION
# This utility constructs high-fidelity extraction execution blueprints and naming rules
# based on operator actions and resolved audio track metadata.
# [>] EXECUTING BLUEPRINT SYNTHESIS
def synthesize_blueprints(
    resolved_tracks: list[dict[str, Any]], user_actions: dict[str, Any]
) -> list[dict[str, Any]]:
    """
    Constructs high-fidelity extraction execution blueprints and naming rules.

    Args:
        resolved_tracks (list[dict[str, Any]]): A list of resolved audio track dictionaries.
        user_actions (dict[str, Any]): The resolved operator action dictionary.

    Returns:
        list[dict[str, Any]]: A list of compiled audio extraction task blueprints.
    """
    # INITIALIZATION: EXTRACTION TASK COLLECTION
    # Instantiates an empty list to hold the compiled audio extraction execution blueprints.
    extraction_tasks: list[dict[str, Any]] = []

    # TRACK PROCESSING & BLUEPRINT COMPILATION
    # Iterates through resolved tracks, maps operator actions, derives output file extensions,
    # and compiles detailed metadata dictionaries for each extraction task.
    for track in resolved_tracks:
        idx = track.get("index")
        action = user_actions.get(f"action_{idx}", "o").lower()

        # EXTENSION DERIVATION
        # Determines the appropriate output file extension depending on whether transcode or copy was selected.
        ext = (
            "opus"
            if action == "o"
            else str(track.get("codec", "data")).lower().split()[0]
        )

        extraction_tasks.append(
            {
                "index": idx,
                "language": track.get("language", "und"),
                "transcode": action == "o",
                "codec": track.get("codec"),
                "duration": track.get("duration"),
                "channels": track.get("channels"),
                "layout": track.get("layout"),
                "sampling_rate": track.get("sampling_rate"),
                "bit_depth": track.get("bit_depth"),
                "bitrate": track.get("bitrate"),
                "compression_mode": track.get("compression_mode"),
                "is_dolby": track.get("is_dolby"),
                "is_dts": track.get("is_dts"),
                "output_name": f"audio_{track.get('language', 'und')}_{idx}.{ext}",
            }
        )

    return extraction_tasks
