from typing import Any

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# VIDEO PROCESSING SUBSYSTEM: CHROMATIC FILTER & TONEMAPPING RESOLUTION
# This utility bifurcates the video processing pipeline based on input color strategy (HDR vs SDR),
# constructing advanced libplacebo tonemapping filters or standard SDR spatial scaling and format filters.
# [>] EXECUTING CHROMATIC FILTER RESOLUTION
def build_chromatic_filters(
    target_res: str = "1280:720",
    strategy: str = "SDR",
    vitals: dict[str, Any] | None = None,
) -> list[str]:
    """
    Bifurcates processing pipeline based on input color strategy (HDR vs SDR).

    Args:
        target_res (str): The target resolution string expression in width:height format. Defaults to '1280:720' (720p).
        strategy (str): The color processing strategy (e.g., DOLBY_VISION_HDR or SDR).
        vitals (dict[str, Any] | None): Video vitals dictionary containing scaling preferences.

    Returns:
        list[str]: A list of generated FFmpeg chromatic and spatial normalization filter strings.
    """
    vitals = vitals or {}
    filters: list[str] = []

    # TARGET RESOLUTION PARSING
    # Splits the target resolution string into individual width and height coordinate components.
    res_w, res_h = target_res.split(":")

    # COLOR STRATEGY BIFURCATION (HDR vs SDR)
    # Routes processing to HDR libplacebo tonemapping or standard SDR spatial normalization.
    if strategy == "DOLBY_VISION_HDR":
        report_status(
            state="proc",
            message="Executing advanced libplacebo tonemapping pipeline (HDR to SDR conversion)",
            context=LogContext(
                component="core.create.builder",
                log_path=log_path,
                silent=True,
                trace_id="builder",
                actor=context.get("user"),
                payload={"strategy": strategy, "target_res": target_res},
            ),
        )
        # LIBPLACEBO SCALING ALGORITHM SELECTION
        # Selects spline scaling if requested in vitals, falling back to mitchell scaling.
        scaling_algo = "spline" if vitals.get("placebo_scaling") else "mitchell"

        # LIBPLACEBO TONEMAPPING FILTER CONSTRUCTION
        # Builds the comprehensive libplacebo filter string with color spaces, tonemapping, and Dolby Vision support.
        libplacebo_str = (
            f"libplacebo=w={res_w}:h={res_h}:force_original_aspect_ratio=decrease:force_divisible_by=2:format=yuv420p10le:"
            f"colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=limited:upscaler={scaling_algo}:downscaler={scaling_algo}:"
            f"tonemapping=mobius:tonemapping_param=2.0:peak_detect=true:smoothing_period=20:scene_threshold_high=3:percentile=99.995:"
            f"contrast_recovery=0.3:brightness=0.03:contrast=1.02:saturation=1.05:gamut_mode=perceptual:apply_dolbyvision=true"
        )
        filters.append(libplacebo_str)
    else:
        report_status(
            state="proc",
            message="Executing standard SDR spatial normalization pipeline",
            context=LogContext(
                component="core.create.builder",
                log_path=log_path,
                silent=True,
                trace_id="builder",
                actor=context.get("user"),
                payload={"strategy": strategy, "target_res": target_res},
            ),
        )

        # SDR SCALING FLAGS CONFIGURATION
        # Configures high-precision placebo scaling flags or defaults to standard spline scaling.
        if vitals.get("placebo_scaling"):
            scale_flags = "spline+accurate_rnd+full_chroma_int"
            report_status(
                state="info",
                message="Placebo-grade high-precision scaling flags engaged: spline+accurate_rnd+full_chroma_int",
                context=LogContext(
                    component="core.create.builder",
                    log_path=log_path,
                    silent=True,
                    trace_id="builder",
                    actor=context.get("user"),
                    payload={"scale_flags": scale_flags},
                ),
            )
        else:
            scale_flags = "spline"

        # SDR FILTER MANIFEST ASSEMBLY
        # Appends scale, aspect ratio correction, and 10-bit pixel format filters for SDR workflow.
        filters.append(
            f"scale={res_w}:{res_h}:flags={scale_flags}:"
            f"force_original_aspect_ratio=decrease:force_divisible_by=2"
        )
        filters.append("setsar=1/1")
        filters.append("format=yuv420p10le")

    # CHROMATIC FILTERS MANIFEST RETURN
    # Returns the compiled list of FFmpeg chromatic and spatial filters.
    return filters
