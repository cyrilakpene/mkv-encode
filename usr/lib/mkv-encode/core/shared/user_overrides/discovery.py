from typing import Any

from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    fetch_filtered,  # type: ignore[import-not-found]
)


# SYSTEM UTILITIES SUBSYSTEM: TUNABLE PARAMETER DISCOVERY & FORENSIC SCANNING
# This utility scans active profile layers to isolate unique tuning vectors and fetch filtered tunable parameters
# based on designated exclusion patterns and global merge rules.
# [>] EXECUTING TUNABLE PARAMETER DISCOVERY
def discover_tunable_parameters(
    profile: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Discovers tunable parameters from active profile layers by isolating unique vectors and filtering telemetry.

    Args:
        profile (dict[str, Any]): The profile dictionary containing active configuration layers.

    Returns:
        tuple[dict[str, Any], dict[str, Any]]: A tuple containing the base layer dictionary and the filtered tunable parameters dictionary.
    """
    # BASE LAYER ISOLATION
    # Retrieves the active layer dictionary from the profile, defaulting to an empty dictionary.
    base_layer: dict[str, dict[str, Any]] = profile.get("active", {})

    # STRUCTURAL FLATTENING & VECTOR ISOLATION
    # Flattens and sorts all unique keys across the sub-dictionaries of the base layer.
    all_keys: list[str] = sorted(
        {key for sub in base_layer.values() for key in sub.keys()}
    )

    # STATUS BROADCAST & DISCOVERY TELEMETRY
    # Emits silent telemetry reporting the completion of the forensic scan and total isolated nodes.
    report_status(
        state="item",
        message=f"Forensic scan successfully completed: {len(all_keys)} tunable nodes isolated.",
        context=LogContext(
            component="core.shared.apply_user_overrides",
            log_path=log_path,
            silent=True,
            trace_id="apply_user_overrides",
            actor=context.get("user"),
            payload={"isolated_nodes": all_keys},
        ),
    )

    # DATA SCRUBBING & ATOMIC FILTERING
    # Fetches filtered tunable parameters using specific exclusion patterns and target keys.
    tunable_params: dict[str, Any] = fetch_filtered(
        path="active",
        source=profile,
        patterns=[
            "#",
            "_",
            "version",
            "identity",
            "path",
            "code",
            "reso",
            "bit",
            "decision_",
        ],
        target_keys=all_keys,
        global_merge=True,
    )

    # TUNABLE PARAMETERS RETURN
    # Returns the base layer and the filtered tunable parameters dictionary.
    return base_layer, tunable_params
