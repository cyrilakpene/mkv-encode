from typing import Any


# AUDIO PROCESSING SUBSYSTEM: UI MAPPING & OPTION BUILDER
# This utility constructs numeric hotkey option mappings and descriptive terminal display states
# for interactive audio selection menus.
# [>] EXECUTING UI MAPPING BUILDER
def build_ui_mapping(
    audio_streams: list[dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, str]]:
    """
    Constructs numeric hotkey option mappings and descriptive terminal display states.

    Args:
        audio_streams (list[dict[str, Any]]): A list of audio stream metadata dictionaries.

    Returns:
        tuple[dict[str, Any], dict[str, str]]: A tuple containing the audio options mapping and the display state dictionary.
    """
    # AUDIO OPTIONS HOTKEY MAPPING
    # Constructs a dictionary mapping string indices to lambda selector callables,
    # capturing the stream index via default argument binding to prevent late-binding closures.
    audio_options = {
        str(s["index"]): (lambda idx=s["index"]: idx) for s in audio_streams
    }

    # DISPLAY STATE FORMATTING
    # Constructs a formatted descriptive string mapping for each stream index,
    # encapsulating language tags, padded codec names, and channel layouts for terminal rendering.
    display_state = {
        str(s["index"]): (
            f"[{s.get('language', 'und').upper()}]  "
            f"{s.get('codec', 'und').upper():<6} | "
            f"{s.get('layout', 'N/A').upper()}"
        )
        for s in audio_streams
    }

    # UI MAPPINGS RETURN
    # Returns the completed audio options mapping and display state dictionaries.
    return audio_options, display_state
