from typing import Any, cast

from .constants import (
    run_profile_selector,  # type: ignore[import-not-found]
    generate_job_id,  # type: ignore[import-not-found]
    fetch_filtered,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    config_file,  # type: ignore[import-not-found]
    RESOLUTION_PATH,  # type: ignore[import-not-found]
    CRF_PATH,  # type: ignore[import-not-found]
    VITAL_RULE,  # type: ignore[import-not-found]
)


# PROFILE ORCHESTRATION SUBSYSTEM: RESOLUTION, STAGING, & REGISTRY INTEGRATION
# This utility executes automated profile categorization based on media vitals, generates hierarchical
# vital paths, fetches filtered base parameters and architectural standards, and stages them into the global registry.
# [>] EXECUTING PROFILE RESOLUTION AND STAGING
def resolve_and_stage_profiles(
    category: dict[str, Any],
    probe_vitals: dict[str, Any],
    registry: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Resolves encoding profiles based on media vitals and stages base parameters and standards into the registry.

    Args:
        category (dict[str, Any]): The initial category dictionary or profile context.
        probe_vitals (dict[str, Any]): The comprehensive media probe vitals dictionary.
        registry (dict[str, Any]): The active global state registry dictionary.

    Returns:
        tuple[dict[str, Any], dict[str, Any]]: A tuple containing the resolved category dictionary and the updated registry.
    """
    # AUTOMATED CATEGORIZATION
    # Retrieves source state from the registry and runs the profile selector using probe vitals and configuration.
    category = run_profile_selector(probe_vitals, config_file)

    # HIERARCHICAL KEY GENERATION & SESSION REGISTRATION
    # Generates a unique vital path based on the vital rule and category, and registers it in the session registry.
    vital_path = generate_job_id(VITAL_RULE, category, True)
    resolution_path = generate_job_id(RESOLUTION_PATH, category, True)

    _, registry = create_global_registry(
        registry=registry,
        category="session",
        selected_profile=category,
    )
    _, registry = create_global_registry(
        registry=registry,
        category="session",
        vital_path=vital_path,
    )

    # PROFILE STATE RESET ON (RE-)SELECTION
    # Clears stale base/active/user layers so the newly selected profile's parameters
    # do not inherit overrides or merged values from a previously selected profile.
    profile_state = registry.setdefault("profile", {})
    profile_state["base"] = {}
    profile_state["user"] = {}
    profile_state["active"] = {}

    # DATA ACQUISITION: BASE X265 PARAMETERS
    # Fetches filtered base x265 encoding parameters from the configuration file using the generated vital path.
    base = fetch_filtered(
        path=vital_path,
        source=cast(dict[str, Any], config_file),
        patterns=["//", "reason"],
        target_keys=["value"],
    )

    # DATA ACQUISITION: ARCHITECTURAL STANDARDS
    # Fetches architectural standards from the standard configuration path, filtering out comment and reasoning patterns.
    standard = fetch_filtered(
        path=resolution_path,
        source=cast(dict[str, Any], config_file),
        patterns=[],
        target_keys=["resolution"],
        flatten_atomic=False,
    )

    # PROJECT-WIDE QUALITY BASELINE
    # Fetches the CRF baseline from the project standard node and merges it with the profile-specific resolution.
    crf_path = fetch_filtered(
        path=CRF_PATH,
        source=cast(dict[str, Any], config_file),
        patterns=[],
        target_keys=["crf"],
        flatten_atomic=False,
    )
    standard = standard | crf_path

    # METADATA STAGING: CORE PROFILE INJECTION
    # Injects the fetched base x265 parameters into the global registry under the base profile category.
    _, registry = create_global_registry(
        registry=registry,
        category="profile.base.x265",
        **base,
    )

    # METADATA STAGING: STANDARD OVERLAY INTEGRATION
    # Integrates the standard architectural overlay parameters into the global registry under the standard profile category.
    _, registry = create_global_registry(
        registry=registry,
        category="profile.base.standard",
        **standard,
    )

    # PROFILE RESOLUTION & STAGING RETURN
    # Returns the resolved category dictionary and the updated state registry.
    return category, registry
