from typing import Any, cast

from .constants import VECTOR_MAP  # type: ignore[import-not-found]


# EVALUATION SUBSYSTEM: EVALUATION NAMESPACE BUILDER
# This utility processes execution manifests, normalizes keys, maps vector configurations,
# and constructs a comprehensive evaluation namespace dictionary for runtime policy checks.
# [>] BUILDING EVALUATION NAMESPACE
def build_eval_namespace(
    manifest: dict[str, Any], profile: dict[str, Any]
) -> dict[str, Any]:
    """
    Constructs and normalizes an evaluation namespace dictionary from a given manifest and profile.

    Args:
        manifest (dict[str, Any]): A dictionary containing manifest configuration and raw parameters.
        profile (dict[str, Any]): A dictionary containing active profile configuration and preset metadata.

    Returns:
        dict[str, Any]: A fully populated and normalized evaluation namespace dictionary.
    """
    # EXTRACT RAW MANIFEST DATA & NORMALIZE KEYS
    # Retrieves the inner manifest dictionary if nested, then replaces hyphens with underscores in all keys.
    raw_manifest: Any = manifest.get("manifest", manifest)
    raw_data: dict[str, Any] = (
        cast(dict[str, Any], raw_manifest) if isinstance(raw_manifest, dict) else {}
    )
    eval_namespace: dict[str, Any] = {
        k.replace("-", "_"): v for k, v in raw_data.items()
    }

    # MAP VECTOR CONFIGURATIONS
    # Iterates through VECTOR_MAP to resolve missing logical keys from parent collections using tuple/list indexing.
    for logical_key, mapping in VECTOR_MAP.items():
        if eval_namespace.get(logical_key) is None and len(mapping) >= 2:
            parent_key, index = mapping[0], mapping[1]
            raw_parent_data: Any = eval_namespace.get(parent_key)

            if isinstance(raw_parent_data, (list, tuple)):
                parent_data = cast(list[Any] | tuple[Any, ...], raw_parent_data)
                if index >= 0 and len(parent_data) > index:
                    eval_namespace[logical_key] = parent_data[index]

    # ACTIVE PROFILE OVERRIDE
    # Uses the active profile as the authoritative parameter state, while telemetry remains authoritative
    # for metrics that do not exist in the active profile.
    active_section_raw: Any = profile.get("active", {})
    if isinstance(active_section_raw, dict):
        active_section = cast(dict[str, Any], active_section_raw)
        active_standard = active_section.get("standard", {})
        active_x265 = active_section.get("x265", {})
        active_nodes = (
            (
                cast(dict[str, Any], active_standard)
                if isinstance(active_standard, dict)
                else {}
            ),
            cast(dict[str, Any], active_x265) if isinstance(active_x265, dict) else {},
        )
        for active_node in active_nodes:
            for key, value in active_node.items():
                normalized_key = key.replace("-", "_")
                if value is not None:
                    eval_namespace[normalized_key] = value

        # DEBLOCK FALLBACK
        # Splits the active deblock pair into the two logical values consumed by suggestion rules.
        deblock = (
            cast(dict[str, Any], active_x265).get("deblock")
            if isinstance(active_x265, dict)
            else None
        )
        if isinstance(deblock, (list, tuple)):
            deblock_pair = cast(list[Any] | tuple[Any, ...], deblock)
            if len(deblock_pair) >= 2:
                eval_namespace["deblock_alpha"] = deblock_pair[0]
                eval_namespace["deblock_beta"] = deblock_pair[1]

    # UPDATE NAMESPACE & RETURN
    # Preserves raw keys while keeping normalized keys intact so condition expressions can reference either form cleanly.
    for k, v in raw_data.items():
        if k not in eval_namespace:
            eval_namespace[k] = v
    return eval_namespace
