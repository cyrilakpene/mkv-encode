from typing import Any, Callable

# IDENTITY SUBSYSTEM: MEDIA STRATEGY ROUTING MAPPING TABLE
# This utility maps media types to strategy evaluation lambdas that dynamically resolve
# the correct naming convention rule key based on payload attributes and metadata.
# [>] EXECUTING STRATEGY MAP DEFINITION
STRATEGY_MAP: dict[str, Callable[[dict[str, Any]], str]] = {
    # SERIES MEDIA STRATEGY
    # Evaluates series payloads, branching to cour-based or standard title-based naming rules.
    "series": lambda d: (
        "series_cour"
        if "cour" in d or d.get("metadata", {}).get("cour")
        else "series_title"
    ),
    # MINI-SERIES MEDIA STRATEGY
    # Evaluates mini-series payloads, routing directly to mini-series title naming rules.
    "mini-series": lambda d: "mini_series_title",
    # MOVIE MEDIA STRATEGY
    # Evaluates feature film payloads, routing to standard movie naming rules.
    "movie": lambda d: "movie_standard",
    # SHORT FILM MEDIA STRATEGY
    # Evaluates short film payloads, routing to single short naming rules.
    "short": lambda d: "short_single",
}


# SYSTEM UTILITIES SUBSYSTEM: STRATEGY RULE RESOLUTION
# This utility retrieves and executes media-specific strategy rule pickers from a global mapping
# based on media type, utilizing fallback lambdas to generate default rule identifiers.
# [>] EXECUTING STRATEGY RULE RESOLUTION
def get_strategy_rule(media_type: str, src: dict[str, Any]) -> str:
    """
    Retrieves and evaluates the strategy rule picker for a given media type and source metadata.

    Args:
        media_type (str): The classification string representing the media type (e.g., 'video', 'audio').
        src (dict[str, Any]): The source metadata dictionary passed to the strategy picker.

    Returns:
        str: The resolved strategy rule string.
    """
    # STRATEGY PICKER LOOKUP
    # Retrieves the appropriate picker function from the strategy map, defaulting to a fallback generator.
    picker = STRATEGY_MAP.get(media_type, lambda d: f"{media_type}_title")

    # STRATEGY EXECUTION & RETURN
    # Executes the resolved picker function with the source metadata and returns the resulting strategy rule string.
    return picker(src)
