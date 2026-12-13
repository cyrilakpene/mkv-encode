from typing import Any, cast

from .constants import (
    Schema,  # type: ignore[import-not-found]
    Section,  # type: ignore[import-not-found]
    Entry,  # type: ignore[import-not-found]
    heuristic_grid_renderer,  # type: ignore[import-not-found]
    CRF_PATH,  # type: ignore[import-not-found]
    fetch_filtered,  # type: ignore[import-not-found]
    config_file,  # type: ignore[import-not-found]
)


# TELEMETRY ANALYSIS SUBSYSTEM: P-QP MARGIN & BAND STATUS FORMATTER
# This utility extracts P-frame quantization parameter averages from telemetry manifests
# or falls back to precomputed headroom/margin metrics, computes the margin relative to the
# configured P-QP headroom threshold, and formats a concise band status tag based on the
# [-5.9, +1.0] reference window without conflicting with queued rule suggestions.
# [>] EXECUTING P-QP MARGIN STATUS FORMATTING
def _format_p_qp_margin_advice(
    manifest: dict[str, Any],
    target_floor: float,
    fallback_margin: Any = None,
) -> str:
    """
    Computes the P-QP margin relative to target_floor and appends a concise band status tag
    based on the [-5.9, +1.0] reference window.

    Args:
        manifest (dict[str, Any]): Telemetry manifest dictionary containing P-frame statistics.
        target_floor (float): Reference QP threshold for computing signed P-QP headroom.
        fallback_margin (Any): Optional fallback margin or headroom value when P-frame stats are unavailable.

    Returns:
        str: Formatted P-QP margin string with band status tag, or an N/A fallback string.
    """
    # P-FRAME STATS EXTRACTION & MARGIN COMPUTATION
    # Computes target_floor minus P-frame average QP from pframe_stats[1], or falls back to fallback_margin.
    pframe_stats_raw = manifest.get("pframe_stats")
    pframe_stats = (
        cast(list[Any] | tuple[Any, ...], pframe_stats_raw)
        if isinstance(pframe_stats_raw, (list, tuple))
        else None
    )

    try:
        if pframe_stats is not None and len(pframe_stats) > 1:
            p_qp_avg = float(pframe_stats[1])
            margin = round(target_floor - p_qp_avg, 2)
        elif fallback_margin is not None:
            margin = round(float(fallback_margin), 2)
        else:
            return "N/A"
    except (TypeError, ValueError):
        return "N/A"

    # BAND STATUS THRESHOLD EVALUATION
    # Evaluates the computed margin against [-5.9, +1.0] to report Above Target, Target Band, Near Floor, or Well Below Floor.
    if margin < -5.9:
        status = "Above Target"
    elif margin <= 0.0:
        status = "Target Band"
    elif margin <= 1.0:
        status = "Near Floor"
    else:
        status = "Well Below Floor"

    # FORMATTED MARGIN OUTPUT
    # Returns the signed margin value alongside its band status tag.
    return f"{margin:+.2f} QP [{status}]"


# ENCODER OPTIMIZATION SUBSYSTEM: DASHBOARD RENDERER & TELEMETRY UI GENERATION
# This utility constructs and renders optimization dashboards, formatting session profiles,
# recommended tuning adjustments, preview staging metrics, P-QP margin guidance, and telemetry banners
# into grid-rendered UI views.
# [>] EXECUTING OPTIMIZATION DASHBOARD RENDERER
def render_optimization_dashboard(
    registry: dict[str, Any],
    suggestions: list[dict[str, Any]],
    is_plateau: bool | None,
    telemetry: dict[str, Any],
    vectors_evaluated: int,
) -> str:
    """
    Renders an optimization dashboard displaying session profile telemetry, P-QP margin guidance,
    tuning suggestions, and preview metrics.

    Args:
        registry (dict[str, Any]): Global registry dictionary containing session state and selected profiles.
        suggestions (list[dict[str, Any]]): List of generated tuning suggestion dictionaries.
        is_plateau (bool | None): Plateau status, or None when history is insufficient.
        telemetry (dict[str, Any]): Telemetry manifest dictionary containing encode metrics and performance data.
        vectors_evaluated (int): Number of target parameter vectors processed for triggered rules.

    Returns:
        str: The rendered optimization dashboard text generated via the heuristic grid rendering engine.
    """

    # SESSION PROFILE EXTRACTION
    # Safely extracts the active profile name from the registry session node.
    session_data = registry.get("session", {})
    profile_node = session_data.get("selected_profile", "")
    if isinstance(profile_node, dict):
        profile_node = cast(dict[str, Any], profile_node)
        selected_profile = str(profile_node.get("profile", "")).replace("_", " ")
    else:
        selected_profile = str(profile_node).replace("_", " ")

    raw_segment_path = session_data.get(
        "preview_path", "/dev/shm/mkv_preview/preview_segment.mkv"
    )

    # MANIFEST TELEMETRY EXTRACTION
    # Extracts manifest telemetry dictionaries and fallback execution metrics.
    manifest = telemetry.get("manifest", {})
    exec_telemetry_raw = manifest.get("execution_telemetry", [])
    exec_telemetry = (
        cast(list[Any] | tuple[Any, ...], exec_telemetry_raw)
        if isinstance(exec_telemetry_raw, (list, tuple))
        else []
    )

    # DYNAMIC SUGGESTION LINE FORMATTING
    # Formats suggestion records into structured telemetry lines, omitting mutation rows for non-tuning constraints.
    adjustment_lines: list[str] = []
    if not suggestions:
        adjustment_lines.append("  [i] No tuning suggestions generated.")
    else:
        for idx, sug in enumerate(suggestions, 1):
            rule_name = sug.get("rule", "unknown_rule")
            target = sug.get("target", "param")
            op = sug.get("operation", "tune")
            curr = sug.get("current_value", "N/A")
            sug_val = sug.get("suggested_value", "N/A")
            priority = sug.get("priority", "standard").upper()
            raw_reason = sug.get("reason", "Standard optimization pass.")

            has_mutation = (
                op is not None
                and sug.get("suggested_value") is not None
                and sug_val != "N/A"
            )

            adjustment_lines.append(
                f" [{idx:02d}]  RULE       : {rule_name:<28} [ Priority: {priority} ]"
            )
            if has_mutation:
                adjustment_lines.append(f"        ├── Target     : {target} (Op: {op})")
                adjustment_lines.append(
                    f"        ├── Mutation   : {curr}  ────>  {sug_val}"
                )
            else:
                if target not in (None, "", "param"):
                    adjustment_lines.append(f"        ├── Target     : {target}")
            adjustment_lines.append(f"        └── Reason     : {raw_reason}")

            if idx < len(suggestions):
                adjustment_lines.append("")  # Spacing between entries

    raw_adjustments_text = "\n".join(adjustment_lines)
    action_count_str = (
        f"{len(suggestions)} Pending Action{'s' if len(suggestions) != 1 else ''}"
    )

    # PREVIEW METRICS FORMATTING
    # Formats duration strings, frame counts, bitrates, and performance indicators cleanly.
    start_time = session_data.get("start_time")
    end_time = session_data.get("end_time")

    if start_time is not None and end_time is not None:
        segment_secs = float(end_time - start_time)
    else:
        segment_secs = manifest.get("total_seconds")

    if segment_secs is None:
        duration_str = "N/A"
    else:
        mins, secs = divmod(int(float(segment_secs) + 0.5), 60)
        duration_str = f"{mins}m {secs}s"

    frame_count = (
        exec_telemetry[0]
        if len(exec_telemetry) > 0
        else manifest.get("preview_frame_count")
    )

    # Extract recorded encode time, fps, bitrate, and QP without substituting sample values.
    actual_elapsed = manifest.get(
        "elapsed_seconds", exec_telemetry[1] if len(exec_telemetry) > 1 else None
    )
    avg_fps = manifest.get(
        "fps", exec_telemetry[2] if len(exec_telemetry) > 2 else None
    )
    avg_bitrate = manifest.get(
        "avg_bitrate", exec_telemetry[3] if len(exec_telemetry) > 3 else None
    )
    avg_qp = manifest.get(
        "avg_qp", exec_telemetry[4] if len(exec_telemetry) > 4 else None
    )

    elapsed_display = "N/A" if actual_elapsed is None else f"{actual_elapsed}s"
    fps_display = "N/A" if avg_fps is None else f"{avg_fps} fps"
    frame_display = "N/A" if frame_count is None else f"{int(frame_count):,}"
    bitrate_display = "N/A" if avg_bitrate is None else str(avg_bitrate)
    qp_display = "N/A" if avg_qp is None else str(avg_qp)

    preview_metrics_text = (
        f"  • Segment Path : {raw_segment_path}\n"
        f"  • Duration     : {duration_str} | Frames: {frame_display} | Bitrate: {bitrate_display} kb/s\n"
        f"  • Performance  : Speed: {elapsed_display} ({fps_display})  │  Avg QP: {qp_display}"
    )

    # PROJECT-WIDE QUALITY BASELINE
    # Resolves the numeric CRF baseline from the project standard node for the P-QP margin.
    crf_config = fetch_filtered(
        path=CRF_PATH,
        source=cast(dict[str, Any], config_file),
        patterns=[],
        target_keys=["crf"],
        flatten_atomic=False,
    )
    crf_floor = float(cast(dict[str, Any], crf_config)["crf"])

    # TELEMETRY HEADER & QP HEADROOM ADVICE
    # Delegates P-QP margin computation and [-5.9, +1.0] CRF guidance formatting to _format_p_qp_margin_advice.
    headroom_display = _format_p_qp_margin_advice(
        manifest,
        target_floor=crf_floor,
    )

    plateau_display = (
        "Insufficient history"
        if is_plateau is None
        else "Detected" if is_plateau else "Not detected"
    )

    telemetry_header = (
        f"          Vectors evaluated: {vectors_evaluated} | Plateau: {plateau_display}\n"
        f"          P-QP margin to {crf_floor:.1f}: {headroom_display}"
    )

    # DASHBOARD CONTENT COMPOSITION
    # Assembles the full dashboard layout text including headers, telemetry reports, adjustments, and metrics.
    dashboard_content = (
        f"  MKV-ENCODE ORCHESTRATOR         │      Profile: {selected_profile}\n"
        "  ────────────────────────────────────────────────────────────────────────────\n"
        "               HEURISTIC TELEMETRY & OPTIMIZATION REPORT\n"
        f"{telemetry_header}\n"
        "  ────────────────────────────────────────────────────────────────────────────\n"
        f"  RECOMMENDED TUNING ADJUSTMENTS ({action_count_str}):\n\n"
        f"{raw_adjustments_text}\n\n"
        "  ────────────────────────────────────────────────────────────────────────────\n"
        "  PREVIEW STAGING METRICS:\n"
        f"{preview_metrics_text}"
    )

    ui_state = {"dashboard_content": dashboard_content}

    # SCHEMA CONSTRUCTION & GRID RENDERING
    # Constructs the grid schema with a single outer container box and invokes the heuristic grid renderer.
    schema = Schema(
        sections=[
            Section(
                id="outer_container",
                label="",
                w=80,
                h="auto",
                x=0,
                y=0,
                has_box=True,
                border_style="single",
                raw_block=True,
                entries=[Entry(state_ref="dashboard_content")],
            ),
        ],
    )

    rendered_output = heuristic_grid_renderer(
        schema=schema.to_dict(),
        state=ui_state,
        width=80,
        height="auto",
    )

    # RENDERED OUTPUT RETURN
    # Returns the finalized grid-rendered dashboard string.
    return rendered_output
