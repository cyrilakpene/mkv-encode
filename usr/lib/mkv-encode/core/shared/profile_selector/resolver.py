from typing import Any


# SYSTEM UTILITIES SUBSYSTEM: SUB-TYPE CATEGORY RESOLUTION
# This utility polls category configuration registries and isolates available sub-types
# for a given master root architectural key.
# [>] EXECUTING SUB-TYPE RESOLUTION
def resolve_subtypes(config: Any, root_key: str) -> list[str]:
    """
    Polls category registries and isolates available sub-types for the detected master root.

    Args:
        config (Any): The configuration loader or data container instance.
        root_key (str): The master root architectural key (e.g., 'DOLBY_VISION_HDR').

    Returns:
        list[str]: A list of available sub-type keys associated with the specified root.
    """
    # CATEGORY DATA RETRIEVAL
    # Retrieves the 'categories' dataset from the configuration container, defaulting to an empty dictionary.
    categories_data: dict[str, Any] = config.get_data(path="categories") or {}

    # SUB-TYPE REGISTRY ISOLATION
    # Isolates the sub-type registry dictionary corresponding to the specified root key.
    sub_type_registry: dict[str, Any] = categories_data.get(root_key, {}).get(
        "sub_types", {}
    )

    # SUB-TYPE KEYS EXTRACTION
    # Extracts and returns all available sub-type identifier keys from the isolated registry.
    return list(sub_type_registry.keys())
