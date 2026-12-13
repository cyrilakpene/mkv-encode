from typing import Any

from .constants import fetch_filtered, FORBIDDEN_VITALS  # type: ignore[import-not-found]


# PROFILE ORCHESTRATION SUBSYSTEM: PROFILE SANITIZATION & PARAMETER FLATTENING
# This utility sanitizes raw profiles by filtering out forbidden vital keys and flattening
# active configuration layers into a unified parameter dictionary.
# [>] EXECUTING PROFILE SANITIZATION & FLATTENING
def sanitize_and_flatten_profile(raw_profile: dict[str, Any]) -> dict[str, Any]:
    """
    Sanitizes raw profile configurations by filtering out forbidden vitals and flattening active parameters.

    Args:
        raw_profile (dict[str, Any]): The raw profile dictionary containing configuration layers.

    Returns:
        dict[str, Any]: A sanitized and flattened dictionary of x265 parameters.
    """
    # FILTERED PARAMETER EXTRACTION
    # Fetches filtered parameters from the active profile path while excluding forbidden vital keys.
    x265_params_dict: dict[str, Any] = fetch_filtered(
        path="active",
        source=raw_profile,
        patterns=FORBIDDEN_VITALS,
        target_keys=[],
        global_merge=True,
    )

    # SANITIZED PARAMETERS RETURN
    # Returns the finalized and scrubbed x265 parameter dictionary.
    return x265_params_dict
