from typing import Any

from .planner import generate_subtitle_blueprint  # type: ignore[import-not-found]
from .runner import execute_subtitle_harvest  # type: ignore[import-not-found]
from .stagers import populate_subtitle_registry  # type: ignore[import-not-found]
from .constants import DEFAULT_GLOBAL_REGISTRY  # type: ignore[import-not-found]


# TIMED-TEXT SIGNAL ORCHESTRATOR: EXTRACTION & TRANSCODE ENGINE
# This module functions as the authoritative gatekeeper for timed-text bitstreams.
# [>] INITIATING LINGUISTIC DNA ISOLATION
def start_subtitle_encode(
    context: dict[str, Any],
) -> tuple[bool, dict[str, Any]]:
    """
    Orchestrates the lifecycle of timed-text asset isolation and processing.

    Args:
        context (dict[str, Any]): The operational context dictionary for execution parameters.

    Returns:
        tuple[bool, dict[str, Any]]: A tuple containing the success status and the updated registry reference.
    """
    # PATH RESOLUTION & CONTEXT EXTRACTION
    # Retrieves the default global registry and extracts session parameters, probe vitals,
    # and the target media source file path.
    registry = DEFAULT_GLOBAL_REGISTRY
    session = registry.get("session", {})
    probe_vitals = registry.get("vitals", {})
    source_path: str = session.get("file_path", "")

    # LOGICAL BLUEPRINTING: HARVEST ORCHESTRATION
    # Generates the subtitle extraction blueprints using forensic probe vitals.
    extracted_subtitle = generate_subtitle_blueprint(probe_vitals)

    # EXECUTION GATEWAY: ATOMIC HARVEST
    # Executes the underlying subtitle harvesting and extraction commands against the source path.
    asset_files = execute_subtitle_harvest(context, source_path, extracted_subtitle)

    # REGISTRY STAGING & POPULATION
    # Unpack the success boolean and updated registry reference, populating metadata.subtitle.{index}
    success, registry = populate_subtitle_registry(
        registry=registry, subtitle_assets=asset_files
    )

    # DISPATCH: RETURNING SUCCESS STATUS AND UPDATED REGISTRY
    # Returns the final operational success flag along with the updated master registry reference.
    return success, registry
