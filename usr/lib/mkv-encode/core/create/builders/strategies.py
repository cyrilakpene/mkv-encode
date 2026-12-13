from typing import Any

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# VIDEO PROCESSING SUBSYSTEM: CHROMATIC FILTER & TONEMAPPING RESOLUTION
# This utility bifurcates the video processing pipeline based on input color strategy (HDR vs SDR),
# constructing advanced libplacebo tonemapping filters or standard SDR spatial scaling and format filters.
# [>] EXECUTING CHROMATIC FILTER RESOLUTION
def build_chromatic_filters(
    target_res: str | None = None,
    strategy: str | None = None,
    vitals: dict[str, Any] | None = None,
) -> list[str]:
    """
    Bifurcates processing pipeline based on input color strategy (HDR vs SDR).

    Args:
        target_res (str | None): Optional target resolution string expression in width:height or widthxheight format.
        strategy (str | None): Optional color processing strategy (e.g., DOLBY_VISION_HDR or SDR).
        vitals (dict[str, Any] | None): Video vitals dictionary containing scaling and SAR preferences.

    Returns:
        list[str]: A list of generated FFmpeg chromatic and spatial normalization filter strings.
    """
    vitals = vitals or {}
    filters: list[str] = []

    # TARGET RESOLUTION NORMALIZATION & PARSING
    # Normalizes 'WxH' or 'W:H' delimiters and splits into individual width and height components.
    resolved_res = str(
        target_res or vitals.get("target_res") or vitals.get("resolution") or "1280:720"
    )
    normalized_res = resolved_res.lower().replace("x", ":")
    res_w, res_h = normalized_res.split(":")

    # STRATEGY RESOLUTION & NORMALIZATION
    # Resolves color strategy from explicit input, vitals, or HDR flags, defaulting to SDR.
    if strategy:
        resolved_strategy = str(strategy)
    elif vitals.get("strategy"):
        resolved_strategy = str(vitals["strategy"])
    elif (
        vitals.get("dovi_profile")
        or vitals.get("is_hdr10_plus")
        or vitals.get("is_hdr")
    ):
        resolved_strategy = "DOLBY_VISION_HDR"
    else:
        resolved_strategy = "SDR"

    # ANAMORPHIC SAR EVALUATION
    # Checks whether source Sample Aspect Ratio (SAR) requires square-pixel pre-correction (e.g., NTSC/PAL DVDs).
    raw_sar = vitals.get("sample_aspect_ratio")
    if raw_sar in (None, ""):
        raw_sar = vitals.get("sar", "1:1")
    sample_aspect_ratio = str(raw_sar or "1:1").replace("/", ":")
    is_anamorphic = bool(vitals.get("is_anamorphic")) or sample_aspect_ratio not in {
        "",
        "0:1",
        "1:1",
        "N/A",
        "n/a",
    }

    # COLOR STRATEGY BIFURCATION (HDR vs SDR)
    # Routes processing to HDR libplacebo tonemapping or standard SDR spatial normalization.
    if resolved_strategy == "DOLBY_VISION_HDR":
        report_status(
            state="proc",
            message="Executing advanced libplacebo tonemapping pipeline (HDR to SDR conversion)",
            context=LogContext(
                component="core.create.builder",
                log_path=log_path,
                silent=True,
                trace_id="builder",
                actor=context.get("user"),
                payload={"strategy": resolved_strategy, "target_res": normalized_res},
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
                payload={"strategy": resolved_strategy, "target_res": normalized_res},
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

        # ANAMORPHIC SQUARE-PIXEL CORRECTION (DVD / NON-1:1 SAR)
        # Converts anamorphic storage pixels into square-pixel display geometry before bounding-box scaling.
        if is_anamorphic:
            report_status(
                state="info",
                message=f"Anamorphic SAR detected ({sample_aspect_ratio}): Applying square-pixel geometry correction.",
                context=LogContext(
                    component="core.create.builder",
                    log_path=log_path,
                    silent=True,
                    trace_id="builder",
                    actor=context.get("user"),
                    payload={"sample_aspect_ratio": sample_aspect_ratio},
                ),
            )
            filters.append(f"scale=trunc(ih*dar/2)*2:ih:flags={scale_flags}")
            filters.append("setsar=1/1")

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
