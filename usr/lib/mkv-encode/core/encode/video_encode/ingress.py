from typing import Any

from .constants import (
    user_input,  # type: ignore[import-not-found]
    base_config,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    probe_file_vitals,  # type: ignore[import-not-found]
    ProbeScope,  # type: ignore[import-not-found]
)


# INGRESS & SYSTEM INITIALIZATION SUBSYSTEM: VITAL PROBING & REGISTRY SYNCHRONIZATION
# This utility initializes ingress source paths, integrates session path data into global registries,
# executes comprehensive FFprobe diagnostics, and synchronizes media vitals into state registries.
# [>] EXECUTING INGRESS AND VITALS INITIALIZATION
def initialize_ingress_and_vitals(
    context: dict[str, Any],
    bins: dict[str, str],
    registry: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """
    Initializes ingress source paths, probes file vitals, and synchronizes global registries.

    Args:
        context (dict[str, Any]): The execution context dictionary required for probing.
        bins (dict[str, str]): A dictionary of binary executable paths.
        registry (dict[str, Any]): The active global state registry dictionary.

    Returns:
        tuple[dict[str, Any], dict[str, Any], dict[str, Any]]: A tuple containing path data, probe vitals, and the updated registry.
    """
    # SOURCE PATH ACQUISITION
    # Acquires validated source path inputs silently using the source path schema configuration.
    path_data = user_input(schema=base_config.SOURCE_PATH_SCHEMA, silent=True)

    # SESSION PATH INTEGRATION
    # Creates and integrates session path entries into the global registry.
    _, registry = create_global_registry(
        registry=registry,
        category="session",
        **path_data,
    )

    # FFPROBE DIAGNOSTICS & VITAL PROBING
    # Extracts the file path from ingress data and executes a comprehensive file vitals probe.
    file_path = path_data.get("file_path", "")
    probe_vitals = probe_file_vitals(file_path, context, bins, ProbeScope.ALL)

    # VITALS STABILIZATION & TELEMETRY SYNCHRONIZATION
    # Synchronizes probed media vitals into the global state registry under the vitals category.
    _, registry = create_global_registry(
        registry=registry,
        category="vitals",
        **probe_vitals,
    )

    # INITIALIZATION RETURN
    # Returns the path data, probe vitals, and updated state registry.
    return path_data, probe_vitals, registry
