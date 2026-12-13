from typing import Any

from .constants import user_input  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: DEVIATION REASON INGRESS GATE
# This module constructs schema definitions for parameter deviations and triggers an interactive user input ingress gate
# to capture operator rationale.
# [>] EXECUTING JUSTIFICATION INGRESS GATE
def gather_deviation_reasons(deviations: list[str]) -> dict[str, str]:
    """
    Builds ingress field specifications for deviated parameter keys and prompts the operator for technical justifications.

    Args:
        deviations (list[str]): List of parameter keys that diverged from base configurations.

    Returns:
        dict[str, str]: Map of parameter keys to user-supplied technical justifications.
    """
    # DEVIATION CHECK: EARLY EXIT
    # Returns an empty dictionary immediately if no parameter deviations are present.
    if not deviations:
        return {}

    # SCHEMA CONSTRUCTION: INGRESS FIELD DEFINITION
    # Generates dynamic input field configurations for each deviated key, assigning custom labels and default rationales.
    reason_schema: list[dict[str, Any]] = [
        {
            "key": k,
            "label": f"Reason for deviation [{k}]",
            "cast": "str",
            "default": "Optimized for current source complexity.",
        }
        for k in deviations
    ]

    # INGRESS GATE EXECUTION: USER INPUT COLLECTION
    # Triggers an interactive, critical, and silent user input prompt using the generated schema to harvest justifications.
    manual_reasons: dict[str, str] = user_input(
        schema=reason_schema, critical=True, silent=True
    )
    return manual_reasons
