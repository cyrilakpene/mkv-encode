import copy
from typing import Any

from .stager import MetadataStager  # type: ignore[import-not-found]
from .models import PipelineConfig  # type: ignore[import-not-found]

# GLOBAL STATE CONTAINER: DEFAULT MODULE-LEVEL SINGLETON
DEFAULT_GLOBAL_REGISTRY: dict[str, dict[str, Any]] = {}


# SYSTEM UTILITIES SUBSYSTEM: GLOBAL REGISTRY FACTORY, SINGLETON STABILIZATION & ACCESS
# This utility initializes core container mappings, manages registry singletons,
# provisions default namespaces, and executes staging cycles to globally stabilize pipeline registries.
# [>] EXECUTING GLOBAL REGISTRY CREATION & SYNCHRONIZATION
def create_global_registry(
    registry: dict[str, dict[str, Any]] | None = None,
    category: str | None = None,
    config: PipelineConfig | None = None,
    **kwargs: Any,
) -> tuple[bool, dict[str, dict[str, Any]]]:
    """
    Factory function to initialize the default pipeline registry structure or update it in-place via staging.

    Args:
        registry (dict[str, dict[str, Any]] | None): The target registry dictionary container. Defaults to the internal singleton.
        category (str | None): The operational category or namespace URI for staging. Optional (only required for updates).
        config (PipelineConfig | None): Runtime configuration rules and templates.
        **kwargs (Any): Additional runtime metadata parameters.

    Returns:
        tuple[bool, dict[str, dict[str, Any]]]: A tuple containing the success boolean and the stabilized registry reference.
    """
    global DEFAULT_GLOBAL_REGISTRY

    # TARGET REGISTRY CONTAINER RESOLUTION
    # Resolves the target registry container, falling back to the default module-level singleton if none is provided.
    target_registry = registry if registry is not None else DEFAULT_GLOBAL_REGISTRY

    # DEFAULT NAMESPACE PROVISIONING
    # Ensures all core operational namespaces exist immediately upon creation.
    default_namespaces: dict[str, dict[str, Any]] = {
        "source": {},
        "task": {},
        "session": {},
        "vitals": {},
        "modified": {},
        "profile": {"base": {}, "user": {}, "active": {}},
        "metadata": {"audio": {}, "subtitle": {}, "vitals": {}},
    }

    for key, default_struct in default_namespaces.items():
        if key not in target_registry:
            target_registry[key] = copy.deepcopy(default_struct)

    # STAGING EXECUTION & CATEGORY VALIDATION
    # Executes the staging cycle across the target operational category if specified;
    # otherwise, bypasses staging and returns the fully provisioned registry container reference.
    if category:
        stager = MetadataStager(
            registry=target_registry,
            config=config,
            category=category,
            **kwargs,
        )
        return stager.stage()

    # UNIFIED REGISTRY MANIFEST RETURN
    # Returns the success status and the updated reference to the registry dictionary container.
    return True, target_registry
