from typing import Any

from .constants import (
    fetch_filtered,  # type: ignore[import-not-found]
    build_vf_chain,  # type: ignore[import-not-found]
    build_x265_string,  # type: ignore[import-not-found]
    build_cli_flags,  # type: ignore[import-not-found]
)


# TEMPORAL PREVIEW SUBSYSTEM: PREVIEW COMMAND SYNTHESIS & PARAMETER EXTRACTION
# This utility extracts tuning nodes, quality and speed vectors, resolution, and strategy parameters
# from registries to synthesize video filter chains, x265 parameter strings, and CLI flags.
# [>] EXECUTING PREVIEW COMMAND SYNTHESIS
def synthesize_preview_commands(
    category: dict[str, Any],
    probe_vitals: dict[str, Any],
    registry: dict[str, Any],
) -> tuple[str, str, str]:
    """
    Synthesizes video filter chains, x265 parameters, and CLI flags for preview generation.

    Args:
        category (dict[str, Any]): The encoding category and profile classification dictionary.
        probe_vitals (dict[str, Any]): The comprehensive media probe vitals dictionary.
        registry (dict[str, Any]): The active global state registry dictionary.

    Returns:
        tuple[str, str, str]: A tuple containing the video filter chain string, x265 parameter string, and CLI flags string.
    """
    # PARAMETER EXTRACTION: TUNING NODES
    # Fetches filtered x265 tuning parameters from the active profile section of the registry.
    x265_params = fetch_filtered(
        path="active",
        source=registry.get("profile", {}),
        patterns=["tune"],
        target_keys=["x265"],
    )

    # PARAMETER EXTRACTION: QUALITY & SPEED VECTORS
    # Fetches filtered CRF, preset, and tune parameters with global merging enabled from the profile registry.
    crf_params = fetch_filtered(
        path="active",
        source=registry.get("profile", {}),
        patterns=["res", "cod", "bit"],
        target_keys=["crf", "preset", "tune"],
        global_merge=True,
    )

    # RESOLUTION AND STRATEGY RETRIEVAL
    # Extracts the active profile, target resolution standard, and categorization strategy.
    active_profile: dict[str, Any] = registry.get("profile", {}).get("active", {})
    standard_node: dict[str, Any] = active_profile.get("standard", {})
    resolution: str = standard_node.get("resolution", "UNKNOWN")
    strategy: str = category.get("category", "DEFAULT")

    # COMMAND STRING CONSTRUCTION
    # Builds the video filter chain string, x265 parameter string, and CLI flag string using extracted configurations.
    build_vf = build_vf_chain(
        target_res=resolution, strategy=strategy, source_vitals=probe_vitals
    )
    build_x265 = build_x265_string(x265_params)
    build_cli = build_cli_flags(vitals=crf_params)

    # SYNTHESIZED COMMANDS RETURN
    # Returns the constructed filter chain, x265 parameters, and CLI flags.
    return build_vf, build_x265, build_cli
