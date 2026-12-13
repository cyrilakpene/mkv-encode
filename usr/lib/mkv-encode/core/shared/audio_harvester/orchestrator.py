from typing import Any

from .discovery import discover_audio  # type: ignore[import-not-found]
from .ui_mapper import build_ui_mapping  # type: ignore[import-not-found]
from .resolver import resolve_selections  # type: ignore[import-not-found]
from .blueprint import synthesize_ingress_schema, synthesize_blueprints  # type: ignore[import-not-found]
from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    user_input,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    ACRONYMS,  # type: ignore[import-not-found]
    MenuConfig,  # type: ignore[import-not-found]
    UIConfig,  # type: ignore[import-not-found]
)


# AUDIO SUBSYSTEM: END-TO-END AUDIO EXTRACTION ORCHESTRATION & MENU CONFIGURATION
# This utility coordinates the end-to-end audio acquisition workflow, discovering streams,
# building interactive menu options via MenuConfig models, gathering operator actions, and synthesizing blueprints.
# [>] EXECUTING AUDIO EXTRACTION ORCHESTRATOR
def orchestrate_audio_extraction(
    state: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Orchestrates the selection and conversion logic for auditory bitstreams using the MenuConfig model.

    Args:
        state (dict[str, Any]): The runtime state dictionary containing source details and configuration parameters.

    Returns:
        list[dict[str, Any]]: A collection of finalized extraction blueprints ready for the multiplexing engine.
    """
    # DISCOVERY & VALIDATION
    # Discovers audio streams from the state dictionary and returns early if none are found.
    audio_streams = discover_audio(state)
    if not audio_streams:
        return []

    # UI MAPPING & DISPLAY STATE ASSEMBLY
    # Builds interactive UI option mappings and display state dictionaries for the discovered audio streams.
    audio_options, display_state = build_ui_mapping(audio_streams)

    # AUDIO DISCOVERY TELEMETRY REPORT
    # Reports the count of discovered audio bitstreams silently before launching the interactive selector.
    report_status(
        state="item",
        message=f"Audio discovery complete: Discovered {len(audio_streams)} auditory bitstreams. Launching interactive track selector.",
        context=LogContext(
            component="core.shared.audio_extractor",
            log_path=log_path,
            silent=True,
            trace_id="orchestrator_audio_extraction",
            actor=context.get("user"),
            payload={"audio_streams_discovered": audio_streams},
        ),
    )

    # INTERACTIVE MENU SELECTION VIA MENUCONFIG MODEL EXECUTION
    # Instantiates and executes a MenuConfig model to prompt the user for audio track selection.
    menu_config = MenuConfig(
        options=audio_options,
        title="DISCOVERED AUDIO BITSTREAMS",
        state=display_state,
        critical=True,
        shorthand=False,
        batch=True,
        ui_config=UIConfig(acronyms=ACRONYMS, row_template="{key:<2}. {val}"),
        allow_back=False,
    )

    selected_indices = menu_config.execute()

    # SELECTION TERMINATION GUARD
    # Returns an empty list early if no tracks were selected by the user.
    if not selected_indices:
        return []

    # SELECTION RESOLUTION
    # Resolves raw user selections into structured audio track dictionaries.
    resolved_tracks = resolve_selections(selected_indices, audio_streams)
    if not resolved_tracks:
        return []

    # INGRESS SCHEMA SYNTHESIS & OPERATOR INTERVENTION
    # Synthesizes dynamic input schemas to prompt for transcode vs. copy decisions.
    ingress_schema = synthesize_ingress_schema(resolved_tracks)

    # COLLECTING SANITIZED USER INTENT: BATCH RESOLUTION
    # Triggers the user_input interface to resolve all staged schemas simultaneously.
    user_actions: dict[str, Any] = (
        user_input(schema=ingress_schema, critical=True, silent=True) or {}
    )

    # BLUEPRINT SYNTHESIS
    # Synthesizes execution task blueprints from the resolved audio tracks and user actions.
    extraction_tasks = synthesize_blueprints(resolved_tracks, user_actions)

    # FINAL TELEMETRY COMMIT
    # Reports completion status if extraction blueprints are successfully stabilized.
    if extraction_tasks:
        report_status(
            state="done",
            message=f"Audio blueprint stabilized: {len(extraction_tasks)} tasks synchronized.",
            context=LogContext(
                component="core.shared.audio_extractor",
                log_path=log_path,
                silent=False,
                trace_id="orchestrator_audio_extraction",
                actor=context.get("user"),
                payload={"staged_tasks": extraction_tasks},
            ),
        )

    # EXTRACTION TASKS MANIFEST RETURN
    # Returns the list of synthesized extraction task blueprints.
    return extraction_tasks
