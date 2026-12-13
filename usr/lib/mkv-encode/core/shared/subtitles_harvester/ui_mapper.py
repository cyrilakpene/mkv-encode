from typing import Any


# SUBTITLE PROCESSING SUBSYSTEM: UI MAPPING & OPTION BUILDER
# This utility constructs numeric hotkey option mappings and descriptive terminal display states
# for interactive subtitle selection menus.
# [>] EXECUTING UI MAPPING BUILDER
def build_ui_mapping(
    subtitles: list[dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, str]]:
    """
    Constructs numeric hotkey option mappings and descriptive terminal display states.

    Args:
        subtitles (list[dict[str, Any]]): A list of subtitle stream metadata dictionaries.

    Returns:
        tuple[dict[str, Any], dict[str, str]]: A tuple containing the subtitle options mapping and the display state dictionary.
    """
    # SUBTITLE OPTIONS HOTKEY MAPPING
    # Constructs a dictionary mapping string indices to callable option selectors.
    subtitle_options = {
        str(s["index"]): (lambda idx=s["index"]: idx) for s in subtitles
    }

    # DISPLAY STATE FORMATTING
    # Constructs a dictionary mapping string indices to formatted descriptive strings for terminal display.
    display_state = {
        str(s["index"]): (
            f"[{s.get('language', 'und').upper():<3}] "
            f"{s.get('codec', 'und').title():<6} | "
            f"Title: {s.get('title', 'N/A')}"
        )
        for s in subtitles
    }

    # UI MAPPINGS RETURN
    # Returns the constructed options mapping and display state dictionaries.
    return subtitle_options, display_state
