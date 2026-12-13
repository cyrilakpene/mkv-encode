from typing import Any, cast

from .sync_handler import handle_database_sync  # type: ignore[import-not-found]
from .overwrite_handler import handle_database_overwrite  # type: ignore[import-not-found]
from .skip_handler import handle_database_skip  # type: ignore[import-not-found]
from .lens import resolve_visual_lens  # type: ignore[import-not-found]
from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    MenuConfig,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    encode_file,  # type: ignore[import-not-found]
    base_config,  # type: ignore[import-not-found]
    shared_config,  # type: ignore[import-not-found]
    DEFAULT_GLOBAL_REGISTRY,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
)


# DATABASE SUBSYSTEM: STATE SYNCHRONIZATION & DATABASE COLLISION RESOLUTION
# This utility synchronizes pipeline state with database records, staging metadata under the task category,
# resolving unique job identifiers, and orchestrating user resolution menus upon database collisions.
# [>] EXECUTING STATE SYNCHRONIZATION WITH DATABASE
def sync_state_with_database(
    mapping: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], bool]:
    """
    Synchronizes pipeline state with database records and handles collision resolution.

    Args:
        mapping (dict[str, Any]): The mapping dictionary for data transformation and persistence.

    Returns:
        tuple[dict[str, Any], dict[str, Any], bool]: A tuple containing the finalized source dictionary,
        session metadata dictionary, and a boolean flag indicating whether an update is required.
    """
    # GLOBAL REGISTRY STAGING: TASK CATEGORY SYNCHRONIZATION
    # Casts the default global registry and runs global registry staging under the task category.
    global_registry = cast(dict[str, Any], DEFAULT_GLOBAL_REGISTRY)
    _, global_registry = create_global_registry(
        registry=global_registry,
        category="task",
        NAMING_CONVENTION_TEMPLATES=base_config.NAMING_CONVENTION_TEMPLATES,
    )

    # IDENTIFIER RESOLUTION: EXTRACTING STABILIZED SIGNATURES
    # Extracts source and session dictionaries from the global registry, along with identity manifests, job IDs, and resolved paths.
    source = global_registry.get("source", {})
    session = global_registry.get("session", {})
    manifest = base_config.IDENTITY_STABILITY_MANIFEST

    job_id: str = session.get("identity_id", "")
    resolved_path: str = session.get("identity_path", "")

    # GUARD CLAUSE: NULL SIGNATURE PROTECTION
    # Returns early if no valid job signature was generated during identifier resolution.
    if not job_id:
        return (
            source,
            session,
            True,
        )

    # REGISTRY PROBE: ATTEMPTING IDENTITY RETRIEVAL
    # Queries the database engine to retrieve existing identity records for the resolved path.
    existing_data = encode_file.get_data(path=resolved_path)

    # DATABASE MISSING IDENTITY GUARD
    # Returns early if no existing identity data is found in the database.
    if not existing_data:
        return source, session, True

    # DATA VISUALIZATION: RENDERING COLLISION METADATA
    # Resolves the visual lens and series view schema to display collision details.
    VIEW_SCHEMA = shared_config.VIEW_SCHEMA

    resolved_view = resolve_visual_lens(
        target_data=source,
        registries=[VIEW_SCHEMA],
        pivot_map=shared_config.PIVOT_MAP,
    )

    # SAFETY CHECK: RESOLVING EMPTY VIEW COLLISIONS
    # Falls back to standard season view schemas if the resolved view payload is empty.
    if not resolved_view:
        resolved_view = VIEW_SCHEMA.get("STANDARD_SEASON", {})

    # DATABASE COLLISION NOTIFICATION: PRINTING PATH VIEW
    # Prints the conflicting database path and view information using the encode file utility.
    encode_file.print_path(path=resolved_path, view=resolved_view)

    # STATE PACKAGING & STRATEGY DISPATCH MAPPING: DEFINING RESOLUTION OPTIONS
    # Constructs the collision resolution state payload and maps menu shorthand choices to their respective handlers.
    state: dict[str, Any] = {
        "source": source,
        "existing_data": existing_data,
        "mapping": mapping,
        "manifest": manifest,
        "resolved_view": resolved_view,
    }
    resolution_options: dict[str, Any] = {
        "[e]dit": handle_database_sync,
        "[o]verwrite": handle_database_overwrite,
        "[s]kip": handle_database_skip,
    }

    # UI ORCHESTRATION: DELEGATED RESOLUTION MENU EXECUTION
    # Instantiates and executes the interactive menu configuration to prompt the user for collision handling.
    resolution_payload = MenuConfig(
        options=resolution_options,
        title="ENTRY ALREADY EXISTS",
        state=state,
        critical=True,
        shorthand=True,
    ).execute()

    # RESOLUTION FINALIZATION: PARSING PAYLOAD RESULTS
    # Parses the menu resolution payload and returns finalized source, session, and update flags if successful.
    if resolution_payload:
        source, update_required = resolution_payload
        return source, session, update_required

    # FAILURE PROTOCOL: LOGIC COLLISION ABORTION
    # Reports a failure status when no valid resolution is selected and aborts synchronization.
    report_status(
        state="fail",
        message=f"Synchronization aborted: No valid resolution selected for job_id={job_id!r}.",
        context=LogContext(
            component="core.shared.sync_state_with_database",
            log_path=log_path,
            silent=False,
            trace_id="sync_state_with_database",
            actor=context.get("user"),
            payload={"job_id": job_id},
        ),
    )
    return source, session, True
