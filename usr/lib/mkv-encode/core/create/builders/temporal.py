from typing import Any
from fractions import Fraction

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# VIDEO PROCESSING SUBSYSTEM: TEMPORAL FILTER RESOLUTION, IVTC & VFR DETECTION
# This utility evaluates temporal consistency, telecine cadence, variable frame rate (VFR) jitter,
# and high-FPS decimation to generate corresponding FFmpeg temporal filters and resolved target frame rates.
# [>] EXECUTING TEMPORAL FILTER RESOLUTION
def resolve_temporal_filters(
    target_fps: str | None = None,
    source_vitals: dict[str, Any] | None = None,
) -> tuple[list[str], float]:
    """
    Evaluates temporal consistency, telecine cadence, VFR jitter, and high-FPS decimation
    to generate corresponding FFmpeg temporal filters.

    Args:
        target_fps (str | None): The target frame rate string expression, or None/'auto' to derive from vitals.
        source_vitals (dict[str, Any] | None): Source video vitals dictionary containing rate and scan metrics.

    Returns:
        tuple[list[str], float]: A tuple containing the list of generated FFmpeg filter strings
        and the numeric floating-point value of the resolved target frame rate.
    """
    # VITAL PARAMETERS & FILTERS INITIALIZATION
    # Normalizes source vitals and initializes the empty list for generated FFmpeg filters.
    vitals = source_vitals or {}
    filters: list[str] = []

    # SOURCE FPS & SCAN METRICS EXTRACTION
    # Extracts average/real frame rate fractions and field scan order from source vitals safely.
    raw_avg = vitals.get("avg_frame_rate")
    if raw_avg in (None, "", 0, 0.0):
        raw_avg = vitals.get("fps", 0.0)

    raw_real = vitals.get("r_frame_rate")
    if raw_real in (None, "", 0, 0.0):
        raw_real = vitals.get("fps", 0.0)

    try:
        src_fps_avg = float(Fraction(str(raw_avg)))
        src_fps_real = float(Fraction(str(raw_real)))
    except (ValueError, TypeError, ZeroDivisionError):
        src_fps_avg = 0.0
        src_fps_real = 0.0

    field_order = str(vitals.get("field_order", "")).lower()
    is_interlaced = (field_order in {"tt", "bb", "tb", "bt"}) or bool(
        vitals.get("is_interlaced", False)
    )
    is_telecined_flag = bool(vitals.get("is_telecined", False))

    # TARGET FPS PARSING & EVALUATION
    # Resolves target_fps from explicit input or chooses between 24000/1001 (~23.976) and 30000/1001 (~29.97)
    # using source vitals.
    if not target_fps or str(target_fps).strip().lower() in {"auto", "default"}:
        if is_telecined_flag or abs(src_fps_real - (24000 / 1001)) < 0.05:
            resolved_target_fps = "24000/1001"
        elif is_interlaced or abs(src_fps_real - (30000 / 1001)) < 0.05:
            resolved_target_fps = "30000/1001"
        else:
            resolved_target_fps = "24000/1001"
    else:
        resolved_target_fps = str(target_fps)

    try:
        target_fps_num = float(Fraction(resolved_target_fps))
    except (ValueError, ZeroDivisionError) as e:
        report_status(
            state="warn",
            message=f"Invalid target frame rate string provided: {resolved_target_fps!r}. Defaulting to standard film rate 23.976.",
            context=LogContext(
                component="core.create.builder",
                log_path=log_path,
                silent=False,
                trace_id="builder",
                actor=context.get("user"),
                exception=str(e),
                payload={"target_fps": resolved_target_fps},
            ),
        )
        resolved_target_fps = "24000/1001"
        target_fps_num = 24000 / 1001

    # CADENCE & RATE DISPARITY EVALUATION
    # Detects NTSC 3:2 telecine candidates (~29.97 -> ~23.976) and variable frame rate (VFR) jitter.
    is_ntsc_to_film = (
        abs(src_fps_real - (30000 / 1001)) < 0.05
        and abs(target_fps_num - (24000 / 1001)) < 0.05
        and field_order != "progressive"
    )
    should_ivtc = is_telecined_flag or is_ntsc_to_film
    is_vfr = abs(src_fps_avg - src_fps_real) > 0.001

    # TEMPORAL FILTER ASSIGNMENT BRANCHES
    # Routes telecined NTSC streams to IVTC (fieldmatch + decimate), interlaced streams to bwdif,
    # and VFR or high-FPS progressive streams to timestamp-normalized fps filtering.
    if should_ivtc:
        report_status(
            state="info",
            message=f"Telecine cadence candidate detected ({src_fps_real:.3f} -> {resolved_target_fps}): Engaging IVTC (fieldmatch + decimate).",
            context=LogContext(
                component="core.create.builder",
                log_path=log_path,
                silent=True,
                trace_id="builder",
                actor=context.get("user"),
                payload={
                    "src_fps_real": src_fps_real,
                    "target_fps": resolved_target_fps,
                    "field_order": field_order or "unspecified",
                },
            ),
        )
        filters.extend(["fieldmatch", "decimate"])
    else:
        if is_interlaced:
            report_status(
                state="info",
                message=f"Interlaced source detected (field_order={field_order}): Engaging motion-adaptive deinterlacing (bwdif).",
                context=LogContext(
                    component="core.create.builder",
                    log_path=log_path,
                    silent=True,
                    trace_id="builder",
                    actor=context.get("user"),
                    payload={"field_order": field_order},
                ),
            )
            filters.append("bwdif=mode=send_frame:parity=auto:deint=all")

        if is_vfr:
            report_status(
                state="info",
                message=f"Variable frame rate (VFR) detected (Avg: {src_fps_avg}, Real: {src_fps_real}). Normalizing timestamps.",
                context=LogContext(
                    component="core.create.builder",
                    log_path=log_path,
                    silent=True,
                    trace_id="builder",
                    actor=context.get("user"),
                    payload={
                        "src_fps_avg": src_fps_avg,
                        "src_fps_real": src_fps_real,
                        "is_vfr": True,
                    },
                ),
            )
            filters.append(f"fps={resolved_target_fps}")
        elif src_fps_real > (target_fps_num + 0.1):
            report_status(
                state="info",
                message=f"High-FPS source detected ({src_fps_real} fps): Decimating stream to target frame rate {resolved_target_fps}.",
                context=LogContext(
                    component="core.create.builder",
                    log_path=log_path,
                    silent=True,
                    trace_id="builder",
                    actor=context.get("user"),
                    payload={
                        "src_fps_real": src_fps_real,
                        "target_fps": resolved_target_fps,
                    },
                ),
            )
            filters.append(f"fps={resolved_target_fps}")

    # TEMPORAL FILTERS MANIFEST RETURN
    # Returns the generated filters list and the numeric target frame rate value.
    return filters, target_fps_num
