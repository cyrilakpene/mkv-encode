from typing import Any

from .discovery import discover_subtitles  # type: ignore[import-not-found]
from .ui_mapper import build_ui_mapping  # type: ignore[import-not-found]
from .resolver import resolve_selections  # type: ignore[import-not-found]
from .blueprint import synthesize_blueprints  # type: ignore[import-not-found]
from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    ACRONYMS,  # type: ignore[import-not-found]
    MenuConfig,  # type: ignore[import-not-found]
    UIConfig,  # type: ignore[import-not-found]
)


# SUBTITLE SUBSYSTEM: END-TO-END SUBTITLE HARVEST ORCHESTRATION & MENU CONFIGURATION
# This utility coordinates the end-to-end subtitle acquisition workflow, discovering streams,
# building interactive menu options via MenuConfig models, gathering user selections, and synthesizing blueprints.
# [>] EXECUTING SUBTITLE HARVEST ORCHESTRATOR
def orchestrator_subtitle_harvest(
    state: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Coordinates the end-to-end subtitle acquisition workflow using the MenuConfig model.

    Args:
        state (dict[str, Any]): The runtime state dictionary containing source details and configuration parameters.

    Returns:
        list[dict[str, Any]]: A list of synthesized harvest task blueprints for the selected subtitle tracks.
    """
    # DISCOVERY & VALIDATION
    # Discovers subtitle streams from the state dictionary and returns early if none are found.
    subtitles = discover_subtitles(state)
    if not subtitles:
        return []

    # UI MAPPING & DISPLAY STATE ASSEMBLY
    # Builds interactive UI option mappings and display state dictionaries for the discovered subtitles.
    subtitle_options, display_state = build_ui_mapping(subtitles)

    # SUBTITLE DISCOVERY TELEMETRY REPORT
    # Reports the count of discovered subtitle bitstreams silently before launching the interactive selector.
    report_status(
        state="item",
        message=f"Subtitle discovery complete: Discovered {len(subtitles)} subtitle bitstreams. Launching interactive track selector.",
        context=LogContext(
            component="core.shared",
            log_path=log_path,
            silent=True,
            trace_id="orchestrator_subtitle_harvest",
            actor=context.get("user"),
            payload={"subtitles_discovered": subtitles},
        ),
    )

    # INTERACTIVE MENU SELECTION VIA MENUCONFIG MODEL EXECUTION
    # Instantiates and executes a MenuConfig model to prompt the user for subtitle track selection.
    menu_config = MenuConfig(
        options=subtitle_options,
        title="DISCOVERED SUBTITLE STREAMS",
        state=display_state,
        critical=True,
        shorthand=False,
        batch=True,
        ui_config=UIConfig(acronyms=ACRONYMS, row_template="{key:<2}. {val}"),
        allow_back=False,
    )

    selected_tracks = menu_config.execute()

    # SELECTION TERMINATION GUARD
    # Returns an empty list early if no tracks were selected by the user.
    if not selected_tracks:
        return []

    # SELECTION RESOLUTION
    # Resolves raw user selections into structured subtitle track dictionaries.
    resolved_tracks = resolve_selections(selected_tracks, subtitles)

    # BLUEPRINT SYNTHESIS
    # Synthesizes execution task blueprints from the resolved subtitle tracks.
    harvest_tasks = synthesize_blueprints(resolved_tracks)

    # FINAL TELEMETRY COMMIT
    # Reports completion status if harvest task blueprints are successfully staged.
    if harvest_tasks:
        report_status(
            state="done",
            message=f"Subtitle execution blueprint successfully stabilized: {len(harvest_tasks)} selected tracks staged.",
            context=LogContext(
                component="core.shared.orchestrator_subtitle_harvest",
                log_path=log_path,
                silent=False,
                trace_id="orchestrator_subtitle_harvest",
                actor=context.get("user"),
                payload={"staged_tracks": harvest_tasks},
            ),
        )

    # HARVEST TASKS MANIFEST RETURN
    # Returns the list of synthesized harvest task blueprints.
    return harvest_tasks
