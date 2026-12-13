from typing import Any

from .constants import VECTOR_MAP  # type: ignore[import-not-found]


# EVALUATION SUBSYSTEM: EVALUATION NAMESPACE BUILDER
# This utility processes execution manifests, normalizes keys, maps vector configurations,
# and constructs a comprehensive evaluation namespace dictionary for runtime policy checks.
# [>] BUILDING EVALUATION NAMESPACE
def build_eval_namespace(
    manifest: dict[str, Any], profile: dict[str, Any]
) -> dict[str, Any]:
    """
    Constructs and normalizes an evaluation namespace dictionary from a given manifest.

    Args:
        manifest (dict[str, Any]): A dictionary containing manifest configuration and raw parameters.

    Returns:
        dict[str, Any]: A fully populated and normalized evaluation namespace dictionary.
    """
    # EXTRACT RAW MANIFEST DATA & NORMALIZE KEYS
    # Retrieves the inner manifest dictionary if nested, then replaces hyphens with underscores in all keys.
    raw_data = manifest.get("manifest", manifest)
    eval_namespace = {k.replace("-", "_"): v for k, v in raw_data.items()}

    # EXTRACT PRESET FROM PROFILE REGISTRY
    # Safely traverses the profile hierarchy to pull the active standard preset.
    try:
        active_standard = profile.get("active", {}).get("standard", {})
        if "preset" in active_standard:
            eval_namespace["preset"] = active_standard["preset"]
    except Exception:
        pass

    # MAP VECTOR CONFIGURATIONS
    # Iterates through VECTOR_MAP to resolve missing logical keys from parent collections using tuple/list indexing.
    for logical_key, mapping in VECTOR_MAP.items():
        if logical_key not in eval_namespace:
            parent_key, index = mapping
            parent_data: list[Any] | tuple[Any, ...] | None = eval_namespace.get(
                parent_key
            )

            if isinstance(parent_data, (list, tuple)) and len(parent_data) > index:
                eval_namespace[logical_key] = parent_data[index]

    # UPDATE NAMESPACE & RETURN
    # Merges raw data back into the namespace to ensure absolute completeness and returns the result.
    eval_namespace.update(raw_data)
    return eval_namespace
