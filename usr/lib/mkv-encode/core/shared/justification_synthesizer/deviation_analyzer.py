from typing import Any

from .constants import fetch_filtered  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: PARAMETER DRIFT & DEVIATION ANALYZER
# This module isolates base and active state parameters and performs differential analysis
# to detect strategic operator mutations.
# [>] EXECUTING DEVIATION ANALYSIS
def analyze_parameter_deviations(
    profile: dict[str, Any], all_keys: list[str]
) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    """
    Flattens base and active parameter hierarchies and isolates keys where active state diverges from base.

    Args:
        profile (dict[str, Any]): Profile layer hierarchy containing base and active layers.
        all_keys (list[str]): List of key vectors to interrogate across namespaces.

    Returns:
        tuple[dict[str, Any], dict[str, Any], list[str]]: A tuple containing (base_params, active_params, deviations).
    """
    # PARALLEL STATE ACQUISITION: DEEP-SCAN FLATTENING
    # Fetches and flattens base parameter states from the profile hierarchy using filtered key targets.
    base_params: dict[str, Any] = fetch_filtered(
        path="base",
        source=profile,
        patterns=[],
        target_keys=all_keys,
        global_merge=True,
    )

    # Fetches and flattens active parameter states from the profile hierarchy using filtered key targets.
    active_params: dict[str, Any] = fetch_filtered(
        path="active",
        source=profile,
        patterns=[],
        target_keys=all_keys,
        global_merge=True,
    )

    # DEVIATION ANALYSIS: DETECTING OPERATOR OVERRIDES
    # Identifies and collects keys present in both parameter dictionaries where active values differ from base values.
    deviations: list[str] = [
        k for k, v in active_params.items() if k in base_params and v != base_params[k]
    ]

    return base_params, active_params, deviations
