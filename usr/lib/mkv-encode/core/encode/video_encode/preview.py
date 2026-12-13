from typing import Any, cast
from functools import partial

from .temporal import configure_temporal_markers  # type: ignore[import-not-found]
from .commands import synthesize_preview_commands  # type: ignore[import-not-found]
from .telemetry import render_optimization_dashboard  # type: ignore[import-not-found]
from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    DynamicMenuEngine,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    run_secure_cmd,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    base_config,  # type: ignore[import-not-found]
    bins,  # type: ignore[import-not-found]
    config_file,
    execute_preview_segment,  # type: ignore[import-not-found]
    apply_user_overrides,  # type: ignore[import-not-found]
    FFMPEG_INDUSTRIAL_METRICS,  # type: ignore[import-not-found]
    gather_industrial_telemetry,  # type: ignore[import-not-found]
    generate_suggestions,  # type: ignore[import-not-found]
    generate_job_id,  # type: ignore[import-not-found]
    PREVIEW_WORKFLOW_CONFIG,  # type: ignore[import-not-found]
)


def _sync_registry(target_reg: dict[str, Any], updated_reg: dict[str, Any]) -> None:
    """Syncs updated registry contents into target_reg in place for workflow callers."""
    if updated_reg is not target_reg:
        target_reg.clear()
        target_reg.update(updated_reg)


# ACTION HANDLER SUBSYSTEM: PLAYBACK HANDLER
# This utility manages media player execution for visual inspection workflows,
# invoking secure command execution for MPV.
# [>] EXECUTING PLAYBACK HANDLER ROUTINE
def handle_play(
    context: dict[str, Any], bins: dict[str, Any], preview: dict[str, Any]
) -> tuple[str | None, dict[str, Any]]:
    """
    Launches the MPV media player for visual inspection and returns the updated context.

    Args:
        context (dict[str, Any]): The current operational execution context and configuration settings.
        bins (dict[str, Any]): A dictionary mapping application binaries (e.g., MPV) to their executable paths.
        preview (dict[str, Any]): A dictionary containing preview metadata, including the media preview path.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal (or None) and the updated context.
    """
    # PREVIEW PATH VERIFICATION & PLAYER INVOCATION
    # Checks if a valid preview file path exists and executes the MPV media player securely in GUI mode.
    if preview.get("preview_path"):
        run_secure_cmd(
            ctx=context,
            cmd=[
                bins["MPV"],
                "--really-quiet",
                preview.get("preview_path", ""),
            ],
            is_gui=True,
        )

    # Return control back to the main render/options state loop
    return "render", context


# ACTION HANDLER SUBSYSTEM: TUNE HANDLER
# This utility processes user parameter adjustment requests, applies configuration overrides to the active registry state,
# and returns the transition signal and updated registry dictionary.
# [>] EXECUTING TUNE HANDLER ROUTINE
def handle_tune(
    context: dict[str, Any], registry: dict[str, Any]
) -> tuple[str | None, dict[str, Any]]:
    """
    Applies user configuration overrides and returns the transition signal and updated registry state dictionary.

    Args:
        context (dict[str, Any]): The current operational execution context.
        registry (dict[str, Any]): The current active registry dictionary containing configuration states and parameters.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal string (e.g., "render")
        and the updated registry dictionary.
    """
    # USER OVERRIDE APPLICATION
    # Delegates override processing to the core configuration manager.
    updated_registry = apply_user_overrides(registry)
    _sync_registry(registry, updated_registry)

    # TRANSITION SIGNAL RETURN
    # Returns the target transition signal to route back to the render state.
    return "render", registry


# ACTION HANDLER SUBSYSTEM: COMMIT HANDLER
# This utility reports parameter stabilization status and sets the archival lock flag,
# preparing the pipeline for production encoding execution.
# [>] EXECUTING COMMIT HANDLER ROUTINE
def handle_commit(
    context: dict[str, Any], registry: dict[str, Any], log_path: str | None
) -> tuple[str | None, dict[str, Any]]:
    """
    Reports parameter stabilization, sets the archival lock flag in context for production encoding,
    and returns a termination transition signal.

    Args:
        context (dict[str, Any]): The operational execution context dictionary.
        registry (dict[str, Any]): The current active global state registry dictionary.
        log_path (str | None): Optional file path to the active log file for reporting status.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing None (signaling loop termination)
        and the updated registry dictionary.
    """
    # STATUS REPORTING & ARCHIVAL LOCK FINALIZATION
    # Reports completion status and parameter stabilization to the logging system, converting the log path if provided.
    report_status(
        state="done",
        message="Parameters successfully stabilized. Initiating final production encode.",
        context=LogContext(
            component="core.encode.start_video_encode",
            log_path=log_path,
            silent=False,
            trace_id="start_video_encode",
            actor=context.get("user"),
            payload={"commit_status": "stabilized"},
        ),
    )

    # ARCHIVAL LOCK SETTING
    # Sets the archival lock flag in the execution context to signal readiness for final production encoding.
    context["archival_lock"] = True

    # WORKFLOW TERMINATION RETURN
    # Returns None as the transition signal to exit the workflow graph loop, along with the registry.
    return None, registry


# PREVIEW SUBSYSTEM: RENDER HANDLER
# Manages temporal preview rendering, command synthesis, telemetry collection,
# optimization suggestion generation with timestamp window context, and dashboard visualization.
# [>] EXECUTING RENDER HANDLER ROUTINE
def render_handler(
    ctx: dict[str, Any],
    reg: dict[str, Any],
    context: dict[str, Any],
    path_data: dict[str, Any],
    probe_vitals: dict[str, Any],
    category: dict[str, Any],
) -> tuple[str | None, dict[str, Any]]:
    """
    Synthesizes preview commands, executes transient preview segments, evaluates telemetry,
    and renders optimization dashboards.

    Args:
        ctx (dict[str, Any]): The runtime execution state dictionary for the preview menu session.
        reg (dict[str, Any]): The active global state registry dictionary.
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        path_data (dict[str, Any]): Dictionary containing media filesystem paths (e.g., input file path).
        probe_vitals (dict[str, Any]): Stream vitals and codec parameters probed from the source file.
        category (dict[str, Any]): Category configuration dictionary defining encoding profiles and rules.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal string and the updated registry dictionary.
    """
    # TEMPORAL INGRESS & BOUNDARIES
    # Resolves preview start/end time markers and syncs them into the registry before rendering.
    time_settings, master_registry = configure_temporal_markers(reg)
    _sync_registry(reg, master_registry)

    # COMMAND STRING SYNTHESIS
    # Synthesizes video filter chains, x265 parameters, and CLI flags from category and registry state.
    build_vf, build_x265, build_cli = synthesize_preview_commands(
        category, probe_vitals, reg
    )

    # RAM-DISK PREVIEW EXECUTION
    # Renders the transient preview segment in /dev/shm using the resolved time bounds and synthesized commands.
    preview = execute_preview_segment(
        context,
        source_path=path_data.get("file_path", ""),
        cli_flags=build_cli,
        x265_params=build_x265,
        start_time=time_settings.get("start_time", ""),
        end_time=time_settings.get("end_time", ""),
        vf_chain=build_vf,
        ram_disk="/dev/shm/mkv_preview",
    )

    # SESSION & ACTIVE PROFILE EXTRACTION
    # Safely resolves the active profile name from session state for telemetry scoping.
    preview_log = str(preview.get("log_path", ""))
    raw_session = reg.get("session", {})
    session: dict[str, Any] = (
        cast(dict[str, Any], raw_session) if isinstance(raw_session, dict) else {}
    )
    raw_profile = session.get("selected_profile", "")
    if isinstance(raw_profile, dict):
        profile_name = cast(dict[str, Any], raw_profile).get("profile", "")
        selected_profile = profile_name if isinstance(profile_name, str) else ""
    else:
        selected_profile = raw_profile if isinstance(raw_profile, str) else ""

    # INDUSTRIAL TELEMETRY COLLECTION
    # Extracts encoding performance and quality metrics from the preview log.
    telemetry = gather_industrial_telemetry(
        preview_log,
        FFMPEG_INDUSTRIAL_METRICS,
        sub_type=("global", selected_profile),
    )

    decision_maker_path = generate_job_id(
        base_config.DATABASE_PATHS["suggestions_path"], category, True
    )
    profile = reg.get("profile", {})

    # SUGGESTION GENERATION
    # Generates parameter suggestions from telemetry and profile state, including session start/end times
    # so plateau tracking can detect preview window changes without mutating telemetry.
    suggestion_input: dict[str, Any] = {
        **telemetry,
        "start_time": session.get("start_time"),
        "end_time": session.get("end_time"),
    }
    is_plateau, suggestions, vectors_evaluated = generate_suggestions(
        suggestion_input, profile, config_file, decision_maker_path
    )
    # TERMINAL SUGGESTION OUTPUT
    # Renders and prints the optimization dashboard to the terminal for operator review.
    rendered_output = render_optimization_dashboard(
        reg, suggestions, is_plateau, telemetry, vectors_evaluated
    )
    print(rendered_output)

    # GLOBAL REGISTRY CREATION & SYNCHRONIZATION
    # Merges preview execution metadata into the session category of the global registry.
    _, updated_reg = create_global_registry(
        category="session",
        registry=reg,
        **preview,
    )
    _sync_registry(reg, updated_reg)

    # STATE RECONCILIATION & RETURN
    # Updates preview session flags in ctx and returns the default menu transition signal.
    ctx["preview"] = preview
    ctx["build_vf"] = build_vf
    ctx["has_rendered"] = True
    return "default", ctx


# PREVIEW SUBSYSTEM: SKIP HANDLER
# This utility manages preview generation bypass requests, logs the bypass action,
# and triggers the commit routine to lock parameters for production encoding.
# [>] EXECUTING SKIP HANDLER ROUTINE
def skip_handler(
    ctx: dict[str, Any],
    reg: dict[str, Any],
    context: dict[str, Any],
    log_path: str | None,
) -> tuple[str | None, dict[str, Any]]:
    """
    Bypasses preview generation, logs the status, commits the encoding parameters,
    and returns a transition signal.

    Args:
        ctx (dict[str, Any]): The runtime execution state dictionary for the preview menu session.
        reg (dict[str, Any]): The active global state registry dictionary.
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        log_path (str | None): Optional file path to the active log file for reporting status.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal string and the updated registry dictionary.
    """
    # BYPASS NOTIFICATION & LOGGING
    # Reports status notification regarding preview bypass to the logging system.
    report_status(
        state="info",
        message="Preview generation bypassed by user.",
        context=LogContext(
            component="core.encode.start_video_encode",
            log_path=log_path,
            silent=True,
            trace_id="start_video_encode",
            actor=context.get("user"),
            payload={"preview_mode": "bypassed"},
        ),
    )

    # COMMIT INVOCATION & LOCK FINALIZATION
    # Invokes the commit handler to finalize parameters and set the archival lock in context.
    handle_commit(context, reg, log_path)
    ctx["archival_lock"] = True

    # STATE RECONCILIATION & RETURN
    # Returns the transition signal and updated registry state.
    return None, ctx


# PREVIEW SUBSYSTEM: TUNE PRE-RENDER HANDLER
# This utility processes user parameter adjustments before any preview has been rendered,
# applying configuration overrides and returning the default transition signal to route to the pre-render menu.
# [>] EXECUTING TUNE PRE-RENDER HANDLER ROUTINE
def tune_pre_handler(
    ctx: dict[str, Any],
    reg: dict[str, Any],
    context: dict[str, Any],
) -> tuple[str | None, dict[str, Any]]:
    """
    Applies user configuration overrides prior to preview rendering and returns the transition signal
    routing back to the pre-render menu state.

    Args:
        ctx (dict[str, Any]): The runtime execution state dictionary for the preview menu session.
        reg (dict[str, Any]): The active global state registry dictionary.
        context (dict[str, Any]): The runtime execution context dictionary for session management.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal string and the updated state context dictionary.
    """
    # USER OVERRIDE APPLICATION & TUNING
    # Delegates override processing to the core configuration tuning manager using active registry states.
    handle_tune(context, reg)

    # STATE RECONCILIATION & RETURN
    # Returns the default transition signal mapping to the pre-render menu configuration along with the context.
    return "default", ctx


# PREVIEW SUBSYSTEM: TUNE POST-RENDER HANDLER
# This utility processes user parameter adjustments after a preview segment has been generated,
# applying configuration overrides and triggering an automatic re-render pass.
# [>] EXECUTING TUNE POST-RENDER HANDLER ROUTINE
def tune_post_handler(
    ctx: dict[str, Any],
    reg: dict[str, Any],
    context: dict[str, Any],
) -> tuple[str | None, dict[str, Any]]:
    """
    Applies user configuration overrides after a preview exists and returns the transition signal
    routing to the automatic re-render state.

    Args:
        ctx (dict[str, Any]): The runtime execution state dictionary for the preview menu session.
        reg (dict[str, Any]): The active global state registry dictionary.
        context (dict[str, Any]): The runtime execution context dictionary for session management.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal string and the updated state context dictionary.
    """
    # USER OVERRIDE APPLICATION & TUNING
    # Delegates override processing to the core configuration tuning manager.
    handle_tune(context, reg)

    # STATE RECONCILIATION & RETURN
    # Returns the default transition signal mapping to the render state to refresh the preview with new settings.
    return "default", ctx


# PREVIEW SUBSYSTEM: PLAY HANDLER
# This utility manages visual forensic playback execution via the media player
# and returns the transition signal and updated registry state.
# [>] EXECUTING PLAY HANDLER ROUTINE
def play_handler(
    ctx: dict[str, Any],
    reg: dict[str, Any],
    context: dict[str, Any],
    bins: dict[str, Any],
) -> tuple[str | None, dict[str, Any]]:
    """
    Launches the media player for visual forensic inspection of the preview segment
    and returns a transition signal and updated registry.

    Args:
        ctx (dict[str, Any]): The runtime execution state dictionary for the preview menu session.
        reg (dict[str, Any]): The active global state registry dictionary.
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        bins (dict[str, Any]): A dictionary mapping application binaries (e.g., MPV) to their executable paths.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal string and the updated registry dictionary.
    """
    # PLAYBACK INVOCATION
    # Launches the secure media player command using the current execution context and preview metadata.
    handle_play(context, bins, ctx.get("preview", {}))

    # STATE RECONCILIATION & RETURN
    # Returns the transition signal and updated registry state.
    return "default", ctx


# PREVIEW SUBSYSTEM: BACK TO PROFILE HANDLER
# This utility handles requests to return from preview/tuning to profile selection,
# clearing any archival lock flag and signaling the preview workflow loop to exit cleanly.
# [>] EXECUTING BACK TO PROFILE HANDLER ROUTINE
def back_to_profile_handler(
    ctx: dict[str, Any],
    _reg: dict[str, Any],
    context: dict[str, Any],
    log_path: str | None,
) -> tuple[str | None, dict[str, Any]]:
    """
    Flags a return to profile selection without committing or locking the session,
    and returns None to exit the temporal preview workflow loop.

    Args:
        ctx (dict[str, Any]): The runtime execution state dictionary for the preview menu session.
        _reg (dict[str, Any]): The active global state registry dictionary.
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        log_path (str | None): Optional file path to the active log file for reporting status.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing None (signaling loop exit) and the updated context dictionary.
    """
    # BACK TO PROFILE NOTIFICATION & LOGGING
    # Reports status notification regarding returning to profile selection to the logging system.
    report_status(
        state="info",
        message="Returning to profile selection from preview loop.",
        context=LogContext(
            component="core.encode.start_video_encode",
            log_path=log_path,
            silent=True,
            trace_id="start_video_encode",
            actor=context.get("user"),
            payload={"action": "back_to_profile"},
        ),
    )

    # STATE RECONCILIATION & RETURN
    # Clears archival lock flags, marks profile re-selection requested, and exits the preview workflow loop.
    ctx["archival_lock"] = False
    context["archival_lock"] = False
    ctx["back_to_profile"] = True
    return None, ctx


# PREVIEW SUBSYSTEM: COMMIT HANDLER
# This utility manages parameter stabilization and archival locking for production encoding,
# setting the lock flag in context and returning the transition signal and updated registry.
# [>] EXECUTING COMMIT HANDLER ROUTINE
def commit_handler(
    ctx: dict[str, Any],
    reg: dict[str, Any],
    context: dict[str, Any],
    log_path: str | None,
) -> tuple[str | None, dict[str, Any]]:
    """
    Invokes the commit handler to finalize parameter stabilization, sets the archival lock flag,
    and returns a transition signal and updated registry.

    Args:
        ctx (dict[str, Any]): The runtime execution state dictionary for the preview menu session.
        reg (dict[str, Any]): The active global state registry dictionary.
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        log_path (str | None): Optional file path to the active log file for reporting status.

    Returns:
        tuple[str | None, dict[str, Any]]: A tuple containing the transition signal string and the updated registry dictionary.
    """
    # COMMIT INVOCATION & LOCK FINALIZATION
    # Invokes the commit routine to report parameter stabilization and secure the archival lock.
    handle_commit(context, reg, log_path)
    ctx["archival_lock"] = True

    # STATE RECONCILIATION & RETURN
    # Returns the transition signal and updated registry state.
    return None, ctx


# PREVIEW SUBSYSTEM: TEMPORAL PREVIEW LOOP & INTERACTIVE ENCODING RECONCILIATION
# This utility coordinates interactive temporal preview loops, configuring time markers, synthesizing
# preview command chains, executing RAM-disk preview segments, handling media playback, and managing user tuning overrides.
# [>] EXECUTING TEMPORAL PREVIEW LOOP ORCHESTRATION
def handle_temporal_preview_loop(
    context: dict[str, Any],
    path_data: dict[str, Any],
    probe_vitals: dict[str, Any],
    category: dict[str, Any],
    registry: dict[str, Any],
) -> tuple[bool, dict[str, Any], str, str, bool]:
    """
    Coordinates the interactive temporal preview loop, handling user tuning, preview generation, and final encode commits.

    Args:
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        path_data (dict[str, Any]): Dictionary containing media filesystem paths (e.g., input file path).
        probe_vitals (dict[str, Any]): Stream vitals and codec parameters probed from the source file.
        category (dict[str, Any]): Category configuration dictionary defining encoding profiles and rules.
        registry (dict[str, Any]): The global registry dictionary maintaining configuration and session state.

    Returns:
        tuple[bool, dict[str, Any], str, str, bool]: A tuple containing the archival lock boolean status, updated registry,
        assembled video filter chain string, generated preview file path, and a flag indicating return to profile selection.
    """
    # TEMPORAL PREVIEW RANGE CONFIGURATION REPORT
    # Reports the configuration of temporal preview ranges silently prior to entering the review loop.
    report_status(
        state="info",
        message="Configuring temporal preview range.",
        context=LogContext(
            component="core.encode.start_video_encode",
            log_path=log_path,
            silent=True,
            trace_id="start_video_encode",
            actor=context.get("user"),
            payload={"action": "configure_temporal_preview_range"},
        ),
    )

    # STATE INITIALIZATION CONTAINER
    # Initializes execution state container for the dynamic menu engine.
    default_vf, _, _ = synthesize_preview_commands(category, probe_vitals, registry)

    state: dict[str, Any] = {
        "archival_lock": False,
        "back_to_profile": False,
        "build_vf": default_vf,
        "preview": {},
        "suggestions": [],
        "has_rendered": False,
    }

    menu = DynamicMenuEngine()

    # STEP HANDLER REGISTRATION WITH EXPLICIT ARGUMENT BINDING
    # Binds global context, bins, and runtime metadata to global handler functions using partial application.

    def _interactive_step(
        ctx: dict[str, Any], _reg: dict[str, Any]
    ) -> tuple[None, dict[str, Any]]:
        """Return a no-op interactive state transition for menu graph lookups."""
        return None, ctx

    # Register interactive workflow prompt states (required for graph lookups)
    menu.register_step("entry", _interactive_step, mode="interactive")
    menu.register_step("pre_render_menu", _interactive_step, mode="interactive")
    menu.register_step("post_render_menu", _interactive_step, mode="interactive")

    # Register option hotkeys with descriptive label suffixes so they render as [r]ender, [t]une, etc.
    menu.register_step("r", _interactive_step, "ender", mode="interactive")
    menu.register_step("t", _interactive_step, "une", mode="interactive")
    menu.register_step("s", _interactive_step, "kip", mode="interactive")
    menu.register_step("p", _interactive_step, "lay", mode="interactive")
    menu.register_step("b", _interactive_step, "ack", mode="interactive")
    menu.register_step("c", _interactive_step, "ommit", mode="interactive")

    # Register operational workflow action steps mapped to compact hotkeys
    menu.register_step(
        "render",
        partial(
            render_handler,
            context=context,
            path_data=path_data,
            probe_vitals=probe_vitals,
            category=category,
        ),
        mode="automatic",
    )
    menu.register_step(
        "skip",
        partial(
            skip_handler,
            context=context,
            log_path=log_path,
        ),
        mode="automatic",
    )
    menu.register_step(
        "tune_pre",
        partial(
            tune_pre_handler,
            context=context,
        ),
        mode="automatic",
    )
    menu.register_step(
        "tune_post",
        partial(
            tune_post_handler,
            context=context,
        ),
        mode="automatic",
    )
    menu.register_step(
        "play",
        partial(
            play_handler,
            context=context,
            bins=bins,
        ),
        mode="automatic",
    )
    menu.register_step(
        "back_to_profile",
        partial(
            back_to_profile_handler,
            context=context,
            log_path=log_path,
        ),
        mode="automatic",
    )
    menu.register_step(
        "commit",
        partial(
            commit_handler,
            context=context,
            log_path=log_path,
        ),
        mode="automatic",
    )

    # WORKFLOW EXECUTION INVOCATION
    # Executes the centralized workflow configuration graph via the dynamic menu engine.
    _success, state = menu.execute_workflow(
        "preview_loop", PREVIEW_WORKFLOW_CONFIG, state, registry
    )

    # LOOP MANIFEST RETURN
    # Extracts finalized paths and returns the archival lock status, registry state, video filter chain, preview path, and back flag.
    preview_path = state.get("preview", {}).get("preview_path", "")
    back_to_profile = bool(state.get("back_to_profile", False))
    return (
        state["archival_lock"],
        registry,
        state["build_vf"],
        preview_path,
        back_to_profile,
    )
