from typing import Any

from .constants import SIGN_SONG_KEYBOARD, create_global_registry  # type: ignore[import-not-found]


# LANGUAGE & FUNCTIONAL PRIORITIZATION: SORTING SUBTITLE ASSETS
# This utility determines priority tiers for subtitle assets based on language,
# forced status, and specific descriptive title keywords.
# [>] EXECUTING SUBTITLE SORT PRIORITY CALCULATION
def subtitle_sort_priority(asset: dict[str, Any]) -> int:
    """
    Computes a sorting priority integer for a given subtitle asset to establish processing order.

    Args:
        asset (dict[str, Any]): Subtitle asset dictionary containing metadata attributes.

    Returns:
        int: An integer representing the priority tier (0 for highest priority, up to 2 for fallback).
    """
    # METADATA EXTRACTION: ASSET ATTRIBUTES
    # Extracts the title, language code, and forced status flag from the asset dictionary.
    title = asset.get("title", "").lower()
    language = asset.get("language", "").lower()
    is_forced = asset.get("is_forced", False)

    # KEYWORD INITIALIZATION: SIGN & SONG IDENTIFIERS
    # References the global keyword collection used to flag tracks containing song lyrics or forced signs.
    sign_song_keywords = SIGN_SONG_KEYBOARD

    # TIER 0 EVALUATION: FORCED & SPECIALIZED TRACKS
    # Assigns top priority (Tier 0) if the subtitle is explicitly forced or contains sign/song keywords in its title.
    if is_forced or any(kw in title for kw in sign_song_keywords):
        return 0

    # TIER 1 EVALUATION: PRIMARY LANGUAGE DIALOGUE
    # Assigns secondary priority (Tier 1) to English dialogue subtitles.
    if language == "eng":
        return 1

    # TIER 2 EVALUATION: FALLBACK / REMAINDER
    # Assigns lowest priority (Tier 2) to all remaining subtitle tracks.
    return 2


# SUBTITLE SUBSYSTEM: TIMED-TEXT METADATA REGISTRY POPULATION & ARRANGEMENT
# This utility orchestrates the batch population of extracted subtitle asset records
# into the global master registry using structured metadata URIs.
# [>] EXECUTING SUBTITLE METADATA POPULATION
def populate_subtitle_registry(
    registry: dict[str, dict[str, Any]], subtitle_assets: list[dict[str, Any]]
) -> tuple[bool, dict[str, dict[str, Any]]]:
    """
    Arranges and populates extracted subtitle assets into the global master registry.

    Args:
        registry (dict[str, dict[str, Any]]): The central master registry dictionary container.
        subtitle_assets (list[dict[str, Any]]): List of compiled asset record dictionaries for subtitle streams.

    Returns:
        tuple[bool, dict[str, dict[str, Any]]]: A tuple containing the global success status and updated registry reference.
    """
    # INITIALIZATION: REGISTRY & STATUS SETUP
    # Sets the fallback global registry reference and initializes the overall success tracking flag to true.
    overall_success = True

    # LANGUAGE & FUNCTIONAL PRIORITIZATION: SORTING SUBTITLE ASSETS
    # Sorts assets using computed priority tiers:
    # Tier 0: Forced or sign/song tracks (positioned first)
    # Tier 1: English ('eng') standard dialogue tracks
    # Tier 2: All remaining foreign/fallback tracks
    sorted_subtitle_assets = sorted(
        subtitle_assets,
        key=subtitle_sort_priority,
    )

    # ASSET ITERATION & STAGING LOOP
    # Iterates over each subtitle asset with a re-indexed position, constructing its unique metadata URI key and populating the registry.
    for new_idx, asset in enumerate(sorted_subtitle_assets, start=1):
        # Override or set the asset index to match the prioritized sequence
        asset["index"] = new_idx
        idx = asset.get("index")
        if idx is None:
            continue

        # Use ONLY the index as the key to reduce nesting under metadata.subtitle
        unique_key = f"metadata.subtitle.{idx}"
        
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
