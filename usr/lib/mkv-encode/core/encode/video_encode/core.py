from typing import Any

from .ingress import initialize_ingress_and_vitals  # type: ignore[import-not-found]
from .profiles import resolve_and_stage_profiles  # type: ignore[import-not-found]
from .preview import handle_temporal_preview_loop  # type: ignore[import-not-found]
from .production import finalize_production_and_consolidate  # type: ignore[import-not-found]
from .constants import (
    bins,  # type: ignore[import-not-found]
    DEFAULT_GLOBAL_REGISTRY,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    synthesize_technical_reasons,  # type: ignore[import-not-found]
)


# VIDEO ENCODING SUBSYSTEM: PIPELINE ORCHESTRATION & PRODUCTION EXECUTION
# This utility orchestrates the end-to-end video encoding pipeline, coordinating ingress initialization,
# profile resolution, temporal preview loops, and production encoding consolidation.
# [>] EXECUTING VIDEO ENCODE PIPELINE
def start_video_encode(context: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    """
    Orchestrates the complete video encoding pipeline from ingress initialization through production consolidation.

    Args:
        context (dict[str, Any]): The execution context dictionary required for pipeline orchestration.

    Returns:
        tuple[bool, dict[str, Any]]: A tuple containing a success boolean flag and the final consolidated state registry.
    """
    # STATE REGISTRY & CATEGORY INITIALIZATION
    # Initializes the default global state registry and an empty category dictionary.
    registry: dict[str, Any] = DEFAULT_GLOBAL_REGISTRY
    category: dict[str, Any] = {}

    # INGRESS & VITALS INITIALIZATION
    # Initializes ingress source paths, probes file vitals, and synchronizes global state registries.
    path_data, probe_vitals, registry = initialize_ingress_and_vitals(
        context, bins, registry
    )

    # PROFILE & PREVIEW RE-SELECTION LOOP
    # Maintains active session state across profile re-selection and preview passes without re-probing ingress,
    # jumping directly into profile selection (e.g., STANDARD SDR BT709 PIPELINE) and looping back when requested.
    archival_lock: bool = False
    build_vf: str = ""

    while True:
        # PROFILE RESOLUTION & PARAMETER HARVESTING
        # Resolves encoding profiles and harvests base parameters and architectural standards into the registry.
        category, registry = resolve_and_stage_profiles(category, probe_vitals, registry)

        # PREVIEW & TEMPORAL AUDIT PHASE
        # Executes the temporal preview loop, acquiring archival locks, filter builders, updated state registries,
        # and checking whether the user requested to return to profile selection.
        archival_lock, registry, build_vf, _, back_to_profile = (
            handle_temporal_preview_loop(
                context, path_data, probe_vitals, category, registry
            )
        )

        if archival_lock or not back_to_profile:
            break

    # PRODUCTION ENCODING & FINAL CONSOLIDATION PHASE
    # Triggers production encoding and final consolidation if the archival lock is validated.
    if archival_lock:
        success, _ = finalize_production_and_consolidate(
            context, bins, build_vf, registry
        )

        # Post-encode technical reason synthesis and registry update for audit trail persistence
        if success:
            technical_reason = synthesize_technical_reasons(registry)
            _, registry = create_global_registry(
                registry=registry, category="modified", **technical_reason
            )

        return success, registry

    # EARLY EXIT & REGISTRY RETURN
    # Returns failure status and the current registry state if the archival lock is not acquired.
    return False, registry
