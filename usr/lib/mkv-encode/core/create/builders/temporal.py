from typing import Any
from fractions import Fraction

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# VIDEO PROCESSING SUBSYSTEM: TEMPORAL FILTER RESOLUTION & VFR DETECTION
# This utility evaluates temporal consistency, variable frame rate (VFR) jitter, and high-FPS decimation
# to generate corresponding FFmpeg temporal filters and resolved target frame rates.
# [>] EXECUTING TEMPORAL FILTER RESOLUTION
def resolve_temporal_filters(
    target_fps: str,
    source_vitals: dict[str, Any] | None,
) -> tuple[list[str], float]:
    """
    Evaluates temporal consistency, VFR jitter, and high-FPS decimation
    to generate corresponding FFmpeg temporal filters.

    Args:
        target_fps (str): The target frame rate string expression.
        source_vitals (dict[str, Any] | None): Source video vitals dictionary containing rate metrics.

    Returns:
        tuple[list[str], float]: A tuple containing the list of generated FFmpeg filter strings
        and the numeric floating-point value of the resolved target frame rate.
    """
    # VITAL PARAMETERS & FILTERS INITIALIZATION
    # Normalizes source vitals and initializes the empty list for generated FFmpeg filters.
    vitals = source_vitals or {}
    filters: list[str] = []

    # TARGET FPS PARSING & EVALUATION
    # Parses the target frame rate string into a float, defaulting to standard film rate on failure.
    try:
        target_fps_num = float(Fraction(target_fps))
    except (ValueError, ZeroDivisionError) as e:
        report_status(
            state="warn",
            message=f"Invalid target frame rate string provided: {target_fps!r}. Defaulting to standard film rate 23.976.",
            context=LogContext(
                component="core.create.builder",
                log_path=log_path,
                silent=False,
                trace_id="builder",
                actor=context.get("user"),
                exception=str(e),
                payload={"target_fps": target_fps},
            ),
        )
        target_fps_num = 23.976

    # SOURCE FPS METRICS EXTRACTION
    # Extracts average and real frame rate fractions from source vitals safely.
    try:
        src_fps_avg = float(Fraction(vitals.get("avg_frame_rate", 0.0)))
        src_fps_real = float(Fraction(vitals.get("r_frame_rate", 0.0)))
    except (ValueError, TypeError, ZeroDivisionError):
        src_fps_avg = 0.0
        src_fps_real = 0.0

    # VARIABLE FRAME RATE (VFR) DETECTION
    # Determines if the source exhibits variable frame rate behavior based on rate disparities.
    is_vfr = abs(src_fps_avg - src_fps_real) > 0.001

    # TEMPORAL FILTER ASSIGNMENT BRANCHES
    # Appends appropriate FFmpeg fps filters based on VFR detection or high-FPS decimation thresholds.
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
        filters.append(f"fps={target_fps}")
    elif src_fps_real > (target_fps_num + 0.1):
        report_status(
            state="info",
            message=f"High-FPS source detected ({src_fps_real} fps): Decimating stream to target frame rate {target_fps}.",
            context=LogContext(
                component="core.create.builder",
                log_path=log_path,
                silent=True,
                trace_id="builder",
                actor=context.get("user"),
                payload={"src_fps_real": src_fps_real, "target_fps": target_fps},
            ),
        )
        filters.append(f"fps={target_fps}")

    # TEMPORAL FILTERS MANIFEST RETURN
    # Returns the generated filters list and the numeric target frame rate value.
    return filters, target_fps_num
