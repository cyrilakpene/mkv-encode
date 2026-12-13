from typing import Any

from .constants import create_global_registry  # type: ignore[import-not-found]


# AUDIO SUBSYSTEM: AUDITORY METADATA REGISTRY POPULATION & ARRANGEMENT
# This utility orchestrates the batch population of extracted audio asset records
# into the global master registry using structured metadata URIs.
# [>] EXECUTING AUDIO METADATA POPULATION
def populate_audio_registry(
    registry: dict[str, dict[str, Any]], audio_assets: list[dict[str, Any]]
) -> tuple[bool, dict[str, dict[str, Any]]]:
    """
    Arranges and populates extracted audio assets into the global master registry.

    Args:
        registry (dict[str, dict[str, Any]]): The central master registry dictionary container.
        audio_assets (list[dict[str, Any]]): List of compiled asset record dictionaries for audio streams.

    Returns:
        tuple[bool, dict[str, dict[str, Any]]]: A tuple containing the global success status and updated registry reference.
    """
    # INITIALIZATION: REGISTRY & STATUS SETUP
    # Sets the fallback global registry reference and initializes the overall success tracking flag to true.
    overall_success = True

    # LANGUAGE PRIORITIZATION: SORTING AUDIO ASSETS
    # Sorts assets so that English ('eng') tracks are positioned first when multiple tracks exist,
    # while preserving single-track and non-English ordering generically.
    if len(audio_assets) > 1:
        sorted_audio_assets = sorted(
            audio_assets,
            key=lambda x: (
                0 if str(x.get("language", "")).strip().lower() == "eng" else 1
            ),
        )
    else:
        sorted_audio_assets = list(audio_assets)

    # ASSET ITERATION & STAGING LOOP
    # Iterates over each audio asset with a re-indexed position, constructing its unique metadata URI key and populating the registry.
    for new_idx, asset in enumerate(sorted_audio_assets, start=1):
        # Override or set the asset index to match the prioritized sequence
        asset["index"] = new_idx
        idx = asset.get("index")
        if idx is None:
            continue

        # Use ONLY the index as the key to reduce nesting under metadata.audio
        unique_key = f"metadata.audio.{idx}"

        # Delegate staging to create_global_registry using the URI category path and unpacking asset key-values
        success, registry = create_global_registry(
            registry=registry, category=unique_key, **asset
        )

        # FAILURE TRACKING: AGGREGATE SUCCESS UPDATE
        # Flips the overall success flag to false if any individual registry population attempt fails.
        if not success:
            overall_success = False

    # GLOBAL REGISTRY SYNC RETURN
    # Returns the aggregate success flag and the synchronized master registry reference.
    return overall_success, registry
