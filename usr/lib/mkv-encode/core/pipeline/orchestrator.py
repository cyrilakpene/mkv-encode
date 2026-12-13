from typing import Any

from .interactive_fallback import interactive_fallback  # type: ignore[import-not-found]
from .schema_router import process_media_schema  # type: ignore[import-not-found]
from .encode_checker import check_existing_encode  # type: ignore[import-not-found]
from .registry_snapshot import save_registry_snapshot  # type: ignore[import-not-found]
from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    DEFAULT_GLOBAL_REGISTRY,  # type: ignore[import-not-found]
    base_config,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    join_metadata_by_signature,  # type: ignore[import-not-found]
    resolve_archival_mapping,  # type: ignore[import-not-found]
    save_session_to_database,  # type: ignore[import-not-found]
    series_config,  # type: ignore[import-not-found]
    start_audio_encode,  # type: ignore[import-not-found]
    start_subtitle_encode,  # type: ignore[import-not-found]
    start_video_encode,  # type: ignore[import-not-found]
)


# PIPELINE SUBSYSTEM: ORCHESTRATION ENTRY POINT & EXECUTION CONTROLLER
# This module coordinates the end-to-end encoding pipeline, handling fallback initialization,
# media schema processing, global registry setup, existing target checks, video/audio/subtitle encoding,
# and final database session persistence.
# [>] EXECUTING PIPELINE ORCHESTRATION ENTRY POINT
def run_pipeline(_args: Any = None) -> bool:
    """
    Coordinates the end-to-end encoding pipeline, managing fallback routines, global registries,
    conditional target checks, media encoding stages, and database session synchronization.

    Args:
        _args (Any): Optional runtime command-line arguments or invocation parameters. Defaults to None.

    Returns:
        bool: True if encoding executed successfully, False if skipped because it already exists.
    """
    # INTERACTIVE FALLBACK INITIALIZATION
    # Executes interactive fallback handling for unconfigured runtime arguments.
    interactive_fallback(_args)

    # MEDIA SCHEMA PROCESSING
    # Processes and resolves the inbound media type schema.
    media_type = process_media_schema()

    # GLOBAL REGISTRY INITIALIZATION & SETUP
    # Initializes the default global registry and updates it with task configuration templates.
    global_registry = DEFAULT_GLOBAL_REGISTRY
    _, global_registry = create_global_registry(
        registry=global_registry,
        category="task",
        NAMING_CONVENTION_TEMPLATES=base_config.NAMING_CONVENTION_TEMPLATES,
    )

    # EXISTING ENCODE CHECK & CONDITIONAL EXECUTION
    # Checks whether an existing target file is present on disk before proceeding with encoding stages.
    if check_existing_encode(global_registry):
        # STREAM ENCODING INITIATION
        # Initiates video, audio, and subtitle encoding workflows sequentially using the active context.
        start_video_encode(context)
        start_audio_encode(context)
        start_subtitle_encode(context)

        registry_snapshot_path = save_registry_snapshot(global_registry)
        report_status(
            state="done",
            message=f"Full registry snapshot saved to {registry_snapshot_path}.",
            context=LogContext(
                component="core.pipeline.run_pipeline",
                log_path=log_path,
                trace_id="run_pipeline",
                actor=context.get("user"),
                payload={"registry_snapshot": str(registry_snapshot_path)},
            ),
        )

        # CONFIGURATION REGISTRY MAPPING
        # Defines configuration mappings for series technical mapping registries.
        CONFIG_REGISTRY = {
            "series": series_config.SERIES_TECHNICAL_MAPPING_REGISTRY,
        }

        # ARCHIVAL MAPPING RESOLUTION
        # Resolves the active archival mapping from the logic manifest and media type.
        active_mapping: Any = resolve_archival_mapping(
            logic_manifest=CONFIG_REGISTRY,
            media_type=media_type,
        )

        session = global_registry.get("session", {})

        # SESSION PERSISTENCE & DATABASE SAVE
        # Saves the completed encoding session and mapping registry to the SQLite database.
        save_session_to_database(
            sources={"registry": global_registry},
            database_path=str(session.get("database_path")),
            mapping_registry=active_mapping if active_mapping is not None else {},
            synthesis_engine=join_metadata_by_signature,
            signatures={"registry": "task"},
            has_changed=True,
            unit_configs=base_config.UNIT_CONFIGS,
        )

        # RETURN SUCCESS STATUS
        # Returns True to signal that encoding executed.
        return True

    # ENCODING SKIPPED BRANCH & TELEMETRY LOGGING
    # Logs a skip notice and retains existing encode data if the operator chooses not to overwrite.
    else:
        report_status(
            state="info",
            message="Skipping encoding execution; retaining existing encode data.",
            context=LogContext(
                component="core.pipeline.run_pipeline",
                log_path=log_path,
                trace_id="run_pipeline",
                actor=context.get("user"),
            ),
        )

        # RETURN SKIP STATUS
        # Returns False to signal that encoding was skipped so the caller can continue to the next episode.
        return False
