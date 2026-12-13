import copy
from typing import Any

from .merger import apply_deep_merge  # type: ignore[import-not-found]
from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: PROFILE STATE STABILIZATION & PARITY ANCHORING
# This utility validates profile categories, ensures structural parity across user and base layers,
# and orchestrates multi-layer deep merging for active profile stabilization.
# [>] EXECUTING PROFILE STATE STABILIZATION
def stabilize_profile_state(registry: dict[str, Any], category: str) -> None:
    """
    Stabilizes profile states by enforcing structural parity and merging user profile layers into active configurations.

    Args:
        registry (dict[str, Any]): The central registry dictionary containing profile data structures.
        category (str): The classification category string used to evaluate profile requirements.

    Returns:
        None
    """
    # PROFILE DICTIONARY RETRIEVAL
    # Retrieves the profile configuration dictionary from the registry, defaulting to an empty state.
    pro = registry.get("profile", {})

    # CATEGORY VALIDATION & PROFILE PARITY CHECK
    # Checks if the category indicates profile processing and verifies user layer structure.
    if category.startswith("profile"):
        if not pro.get("user") or "standard" not in pro.get("user", {}):
            pro["user"] = {key: {} for key in pro.get("base", {}).keys()}

        # ACTIVE PARITY ANCHORING & STRUCTURAL CLONING
        # Clones the base profile configuration into the active layer if missing and logs structural anchoring.
        if not pro.get("active") or "standard" not in pro.get("active", {}):
            pro["active"] = copy.deepcopy(pro.get("base", {}))
            report_status(
                state="info",
                message="Profile anchoring complete: Full structural parity established across base and active layers.",
                context=LogContext(
                    component="core.create.metadata",
                    log_path=log_path,
                    silent=True,
                    trace_id="metadata",
                    actor=context.get("user"),
                    payload={"category": category, "action": "parity_anchoring"},
                ),
            )

        # MULTI-LAYER DEEP MERGE STABILIZATION
        # Retrieves the user layer and merges it recursively into the active profile structure.
        user_layer = pro.get("user", {})
        apply_deep_merge(pro["active"], user_layer)

        # STATUS REPORTING: STABILIZATION SUCCESS
        # Reports the successful stabilization of the cumulative multi-layer deep merge in silent mode.
        report_status(
            state="item",
            message="Profile resolution complete: Cumulative multi-layer deep merge successfully stabilized.",
            context=LogContext(
                component="core.create.metadata",
                log_path=log_path,
                silent=True,
                trace_id="metadata",
                actor=context.get("user"),
                payload={"category": category, "action": "deep_merge_stabilization"},
            ),
        )
