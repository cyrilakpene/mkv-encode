from typing import Any


# SYSTEM UTILITIES SUBSYSTEM: FORENSIC DNA EVALUATION & COLOR-SPACE BRANCHING
# This utility evaluates forensic metadata to determine the root color-space architectural branch
# by scanning for Dolby Vision profiles or falling back to standard SDR configurations.
# [>] EXECUTING FORENSIC DNA EVALUATION
def evaluate_dna(probe: dict[str, Any]) -> str:
    """
    Evaluates forensic metadata to determine the root color-space architectural branch.

    Args:
        probe (dict[str, Any]): The forensic metadata dictionary containing stream vitals.

    Returns:
        str: The resolved root key string ('DOLBY_VISION_HDR' or 'STANDARD_SDR_BT709').
    """
    # FORENSIC SCANNING: DOLBY VISION SIGNATURE DETECTION
    # Scans forensic vitals for Dolby Vision profile identifiers (Profiles 5, 7, and 8).
    is_dovi: bool = probe.get("dovi_profile") in [5, 7, 8]

    # ROOT KEY RESOLUTION
    # Determines and returns the appropriate color-space architectural branch key based on Dolby Vision detection.
    root_key: str = "DOLBY_VISION_HDR" if is_dovi else "STANDARD_SDR_BT709"
    return root_key
