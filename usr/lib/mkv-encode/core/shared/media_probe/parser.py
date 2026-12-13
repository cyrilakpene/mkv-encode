from typing import Any


# SYSTEM UTILITIES SUBSYSTEM: METADATA TAG RESOLUTION
# This utility resolves stream or container metadata tag values from raw tag dictionaries,
# supporting exact key matches and language-suffixed keys (e.g., DURATION-eng) with empty-value protection.
# [>] EXECUTING METADATA TAG RESOLUTION
def get_tag_value(tags: dict[str, Any], base_key: str) -> Any:
    """
    Resolves a metadata tag value by exact key first, then by language-suffixed keys.

    Args:
        tags (dict[str, Any]): Stream or container metadata tag dictionary.
        base_key (str): The base tag name to look up (e.g., 'DURATION', 'BPS', 'NUMBER_OF_FRAMES').

    Returns:
        Any: The matching non-empty tag value, or None if no valid entry is found.
    """
    # EMPTY TAG DICTIONARY GUARD
    # Returns None immediately if the tags dictionary is missing or empty.
    if not tags:
        return None

    # EXACT KEY LOOKUP
    # Returns the tag value directly if the exact base key exists and is non-empty.
    if base_key in tags and tags[base_key] not in (None, ""):
        return tags[base_key]

    # LANGUAGE-SUFFIXED TAG SCAN
    # Searches for suffixed keys (such as '<BASE_KEY>-eng') and returns the first non-empty match.
    prefix = f"{base_key}-"
    for k, v in tags.items():
        if k.startswith(prefix) and v not in (None, ""):
            return v

    # FALLBACK RETURN
    # Returns None if neither an exact key nor a matching suffixed tag yields a value.
    return None


# SYSTEM UTILITIES SUBSYSTEM: TEMPORAL DNA PARSING & DURATION TRANSLATION
# This utility translates raw forensic duration values into standardized floating-point seconds,
# supporting colon-delimited time strings (HH:MM:SS) and direct numeric casting with robust error protection.
# [>] EXECUTING TEMPORAL DNA PARSING
def parse_temporal_dna(raw_val: Any) -> float:
    """
    Translates raw forensic duration into float seconds.

    Args:
        raw_val (Any): The raw duration value (string, float, or int) to parse.

    Returns:
        float: The parsed duration in floating-point seconds, or 0.0 if parsing fails.
    """
    # NULL & EMPTY VALUE PROTECTION
    # Returns 0.0 immediately if the raw value is empty, null, or falsy.
    if not raw_val:
        return 0.0

    # COLON-DELIMITED STRING PARSING: HH:MM:SS FORMAT
    # Checks if the input is a timestamp string containing colons and parses hours, minutes, and seconds.
    if isinstance(raw_val, str) and ":" in raw_val:
        try:
            h, m, s = raw_val.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
        except (ValueError, TypeError):
            # EXCEPTION FALLBACK: TIMESTAMP PARSING ERROR
            # Returns 0.0 if splitting or numeric conversion fails on the timestamp string.
            return 0.0

    # DIRECT NUMERIC CASTING
    # Attempts to cast non-timestamp raw values directly to floating-point numbers.
    try:
        return float(raw_val)
    except (ValueError, TypeError):
        # EXCEPTION FALLBACK: NUMERIC CASTING ERROR
        # Returns 0.0 if the raw value cannot be converted to a float.
        return 0.0


# SYSTEM UTILITIES SUBSYSTEM: TEMPORAL DENSITY (FPS) RESOLUTION
# This utility resolves the video stream's temporal density (frames per second) from raw inputs,
# supporting rational fraction strings and direct numeric values, with heuristic fallback to total frame counts and duration.
# [>] EXECUTING TEMPORAL DENSITY RESOLUTION
def parse_fps(raw_fps: Any, tags: dict[str, Any], duration: float) -> float:
    """
    Resolves temporal density (FPS) with heuristic fallback to frame counts.

    Args:
        raw_fps (Any): The raw frame rate value (string fraction, float, or int) to parse.
        tags (dict[str, Any]): Stream or format tag dictionary for fallback metadata retrieval.
        duration (float): The total media stream duration in seconds.

    Returns:
        float: The resolved frames per second (FPS) value, or 0.0 if resolution fails.
    """
    # VARIABLE INITIALIZATION: DEFAULT FPS
    # Initializes the temporal density variable to a default zero state.
    v_fps = 0.0

    # RATIONAL & FLOATING-POINT PARSING BLOCK
    # Attempts to parse rational fraction strings (e.g., '30000/1001') or cast direct numeric values.
    try:
        if isinstance(raw_fps, str) and "/" in raw_fps and raw_fps != "0/0":
            num, den = map(int, raw_fps.split("/"))
            v_fps = num / den if den != 0 else 0.0
        else:
            v_fps = float(raw_fps)
    except (ValueError, ZeroDivisionError):
        # EXCEPTION FALLBACK: PARSING ERROR TRAP
        # Resets FPS to 0.0 if rational splitting, division, or numeric casting fails.
        v_fps = 0.0

    # HEURISTIC FALLBACK: FRAME COUNT & DURATION CALCULATION
    # If standard FPS resolution yields zero, calculates temporal density using total frame counts
    # (supporting both exact and language-suffixed NUMBER_OF_FRAMES tags) and stream duration.
    if v_fps == 0.0:
        total_frames = int(get_tag_value(tags, "NUMBER_OF_FRAMES") or 0)
        if total_frames > 0 and duration > 0:
            v_fps = total_frames / duration

    # FINAL RESOLUTION RETURN
    # Returns the successfully resolved or calculated frames per second value.
    return v_fps


# SYSTEM UTILITIES SUBSYSTEM: TRUE BIT-DEPTH RESOLUTION
# This utility resolves the true bit-depth of a video stream using raw sample specifications
# and pixel format substring heuristics.
# [>] EXECUTING BIT-DEPTH RESOLUTION
def resolve_bit_depth(pix_fmt: str, raw_bits: int) -> int:
    """
    Resolves true bit-depth bitstream via heuristics and raw sample specs.

    Args:
        pix_fmt (str): The pixel format string reported by the media stream.
        raw_bits (int): The raw bits-per-sample value provided by metadata.

    Returns:
        int: The resolved true bit-depth (e.g., 8, 10, or 12).
    """
    # RAW SAMPLE SPECIFICATION CHECK
    # Returns the raw bits-per-sample value directly if it is explicitly provided and valid (> 0).
    if raw_bits > 0:
        return raw_bits

    # 10-BIT PIXEL FORMAT HEURISTIC MATCH
    # Checks for standard 10-bit little-endian, big-endian, or packed pixel format indicators.
    elif any(x in pix_fmt for x in ["10le", "10be", "p10", "10p"]):
        return 10

    # 12-BIT PIXEL FORMAT HEURISTIC MATCH
    # Checks for standard 12-bit little-endian, big-endian, or packed pixel format indicators.
    elif any(x in pix_fmt for x in ["12le", "12be", "p12", "12p"]):
        return 12

    # DEFAULT 8-BIT FALLBACK
    # Falls back to standard 8-bit depth if no higher bit-depth indicators match.
    return 8
