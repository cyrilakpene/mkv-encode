from typing import Any, cast


# SYSTEM UTILITIES SUBSYSTEM: PARAMETER SERIALIZATION & SYNTAX NORMALIZATION
# This utility serializes individual key-value pairs into x265 encoder parameter syntax,
# handling underscore-to-hyphen normalization, lists, booleans, nulls, and standard values.
# [>] EXECUTING PARAMETER SERIALIZATION
def serialize_parameter(key: str, val: Any) -> str | None:
    """
    Serializes an individual key-value pair into x265 parameter syntax,
    handling hyphenation normalization, lists, booleans, and null protection.

    Args:
        key (str): The configuration parameter key name.
        val (Any): The corresponding parameter value to serialize.

    Returns:
        str | None: The formatted 'key=value' string, or None if the value is null or empty.
    """
    # NULL & EMPTY VALUE PROTECTION
    # Skips parameter serialization and returns None for undefined, null, or blank values.
    if val is None or val == "":
        return None

    # HYPHENATION NORMALIZATION
    # Converts JSON-compliant underscores to x265-compliant hyphens (e.g., 'aq_mode' becomes 'aq-mode').
    clean_key: str = str(key).replace("_", "-")

    formatted_val: str = ""

    if isinstance(val, list):
        # LIST SERIALIZATION: COMMA-DELIMITED MAPPING
        # Maps list items (e.g., [-1, -1]) into a comma-delimited string for multi-value parameters like deblock.
        if not val:
            return None
        new_val = cast(list[int], val)
        formatted_val = ",".join(map(str, new_val))

    elif isinstance(val, bool):
        # BOOLEAN SERIALIZATION: BINARY FLAG CONVERSION
        # Converts Python booleans (True/False) to x265 binary standard values (1/0).
        formatted_val = "1" if val else "0"

    else:
        # DEFAULT STRING CASTING
        # Casts standard numeric or string parameter values directly to strings.
        formatted_val = str(val)

    return f"{clean_key}={formatted_val}"
