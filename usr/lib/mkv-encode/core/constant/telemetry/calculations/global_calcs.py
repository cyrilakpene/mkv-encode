from typing import Any, cast
from collections.abc import Sequence


# TELEMETRY ANALYSIS SUBSYSTEM: B-FRAME & P-FRAME QUANTIZATION DELTA CALCULATOR
# This utility extracts B-frame and P-frame quantization parameter statistics from telemetry metrics dictionaries,
# computes the statistical delta between them, and returns the rounded floating-point difference.
# [>] EXECUTING B-FRAME & P-FRAME QP DELTA CALCULATION
def p_b_qp_delta(metrics: dict[str, Any]) -> float:
    """
    Computes the quantization parameter (QP) delta between B-frames and P-frames from telemetry metrics.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics, including frame statistics.

    Returns:
        float: The rounded floating-point QP delta between B-frames and P-frames, or 0.0 if stats are missing.
    """
    bframe_stats = metrics.get("bframe_stats")
    pframe_stats = metrics.get("pframe_stats")

    if bframe_stats and pframe_stats:
        return round(float(bframe_stats[1]) - float(pframe_stats[1]), 2)

    return 0.0


# TELEMETRY ANALYSIS SUBSYSTEM: BITRATE CONVERSION & MEGABIT-PER-SECOND NORMALIZER
# This utility extracts execution telemetry or summary bitrate metrics, accesses raw bitrate indicators,
# converts kilobit or megabit values into megabits per second (Mbps), and returns the rounded floating-point rate.
# [>] EXECUTING BITRATE MBPS COMPUTATION
def bitrate_mbps(metrics: dict[str, Any]) -> float:
    """
    Computes the encoding bitrate in megabits per second (Mbps) from execution telemetry
    or FFmpeg summary metrics.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics and execution/summary data.

    Returns:
        float: The rounded bitrate in Mbps, or 0.0 if bitrate telemetry is unavailable.
    """
    # EXECUTION TELEMETRY EXTRACTION
    # Reads the encoded bitrate (kb/s) at index 3 from execution_telemetry when available.
    exec_telemetry: list[Any] | tuple[Any, ...] | None = metrics.get(
        "execution_telemetry"
    )
    if isinstance(exec_telemetry, (list, tuple)) and len(exec_telemetry) > 3:
        try:
            return round(float(exec_telemetry[3]) / 1000, 2)
        except (TypeError, ValueError):
            pass

    # FINAL SUMMARY BITRATE FALLBACK
    # Falls back to the encoded bitrate (kb/s) at index 1 from final_summary for FFmpeg/preview logs.
    final_summary: list[Any] | tuple[Any, ...] | None = metrics.get("final_summary")
    if isinstance(final_summary, (list, tuple)) and len(final_summary) > 1:
        try:
            return round(float(final_summary[1]) / 1000, 2)
        except (TypeError, ValueError):
            pass

    # STREAM / CONTAINER BITRATE FALLBACKS
    # Checks pre-extracted source bitrate in Mbps or kb/s before defaulting to 0.0.
    if metrics.get("source_bitrate_mbps"):
        try:
            return round(float(metrics["source_bitrate_mbps"]), 2)
        except (TypeError, ValueError):
            pass

    if metrics.get("source_bitrate_kbps"):
        try:
            return round(float(metrics["source_bitrate_kbps"]) / 1000, 2)
        except (TypeError, ValueError):
            pass

    return 0.0


# TELEMETRY ANALYSIS SUBSYSTEM: SOURCE BITRATE MEGABIT-PER-SECOND CONVERSION
# This utility extracts raw source bitrates or fallback bitrate/byte metrics from telemetry dictionaries,
# normalizes bit and byte values, converts them into megabits per second (Mbps), and returns the rounded rate.
# [>] EXECUTING SOURCE BITRATE MBPS COMPUTATION
def source_mbps(metrics: dict[str, Any]) -> float:
    """
    Computes the source bitrate in megabits per second (Mbps) from raw telemetry metrics
    or fallback bitrate/duration/byte fields.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics and raw bit values.

    Returns:
        float: The rounded source bitrate in Mbps.
    """
    # RAW STREAM BPS EXTRACTION
    # Uses source_bps_raw directly when available and positive.
    raw_bps = metrics.get("source_bps_raw")
    if raw_bps:
        try:
            bps_val = float(raw_bps)
            if bps_val > 0:
                return round(bps_val / 1_000_000, 2)
        except (TypeError, ValueError):
            pass

    # DIRECT MBPS FALLBACK
    # Falls back to pre-extracted source_bitrate_mbps if present.
    if metrics.get("source_bitrate_mbps"):
        try:
            mbps_val = float(metrics["source_bitrate_mbps"])
            if mbps_val > 0:
                return round(mbps_val, 2)
        except (TypeError, ValueError):
            pass

    # KILOBIT TO MEGABIT FALLBACK
    # Converts source_bitrate_kbps from kb/s to Mbps when available.
    if metrics.get("source_bitrate_kbps"):
        try:
            kbps_val = float(metrics["source_bitrate_kbps"])
            if kbps_val > 0:
                return round(kbps_val / 1000, 2)
        except (TypeError, ValueError):
            pass

    # BYTE & DURATION DERIVATION FALLBACK
    # Computes bitrate from source_total_bytes and total_seconds when explicit bitrate fields are absent.
    total_bytes = metrics.get("source_total_bytes")
    seconds = metrics.get("total_seconds")
    if total_bytes and seconds:
        try:
            bytes_val = float(total_bytes)
            sec_val = float(seconds)
            if bytes_val > 0 and sec_val > 0:
                return round((bytes_val * 8) / sec_val / 1_000_000, 2)
        except (TypeError, ValueError):
            pass

    # DEFAULT ZERO RETURN
    # Returns 0.0 when no valid source bitrate information can be resolved.
    return 0.0


# TELEMETRY ANALYSIS SUBSYSTEM: DURATION TIME STRING PARSER & TOTAL SECONDS CONVERTER
# This utility extracts preview or source duration timestamp strings from telemetry metrics,
# parses hours, minutes, and seconds, and computes the total rounded duration in seconds.
# [>] EXECUTING TOTAL SECONDS COMPUTATION
def total_seconds(metrics: dict[str, Any]) -> float:
    """
    Parses a time duration string (HH:MM:SS.ms) from telemetry metrics and computes total seconds.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics and duration strings.

    Returns:
        float: The total rounded duration in seconds, or 0.0 if parsing fails or values are invalid.
    """
    duration_raw = (
        metrics.get("preview_duration_raw")
        or metrics.get("source_duration_raw")
        or "00:00:00.0"
    )

    if not isinstance(duration_raw, str):
        return 0.0
    if ":" not in duration_raw:
        return 0.0

    parts = duration_raw.split(":")
    if len(parts) != 3:
        return 0.0

    try:
        return round(
            sum(x * float(value) for x, value in zip([3600, 60, 1], parts)),
            2,
        )
    except (TypeError, ValueError):
        return 0.0


# TELEMETRY ANALYSIS SUBSYSTEM: PREVIEW BITRATE MEGABIT-PER-SECOND CONVERSION
# This utility extracts execution telemetry metrics for preview sessions, accesses raw bitrate data,
# converts kilobits into megabits per second (Mbps), and returns the rounded floating-point rate.
# [>] EXECUTING PREVIEW BITRATE MBPS COMPUTATION
def preview_mbps(metrics: dict[str, Any]) -> float:
    """
    Computes the preview encoding bitrate in megabits per second (Mbps) from execution telemetry metrics.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics and execution data.

    Returns:
        float: The rounded preview bitrate in Mbps, or 0.0 if execution telemetry is unavailable.
    """
    execution_telemetry = metrics.get("execution_telemetry")
    if not execution_telemetry:
        return 0.0

    return round(float(execution_telemetry[3]) / 1000, 2)


# TELEMETRY ANALYSIS SUBSYSTEM: MEGABYTES PER MINUTE RATE CALCULATOR
# This utility extracts execution telemetry metrics, computes data transfer throughput in megabytes per minute (MB/min),
# and returns the rounded floating-point conversion rate.
# [>] EXECUTING MEGABYTES PER MINUTE COMPUTATION
def mb_per_min(metrics: dict[str, Any]) -> float:
    """
    Computes the data transfer rate in megabytes per minute (MB/min) from execution telemetry metrics.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics and execution data.

    Returns:
        float: The rounded transfer rate in MB/min, or 0.0 if execution telemetry is unavailable.
    """
    execution_telemetry = metrics.get("execution_telemetry")
    if not execution_telemetry:
        return 0.0

    return round(float(execution_telemetry[3]) * 60 / 8192, 2)


# TELEMETRY ANALYSIS SUBSYSTEM: PROJECTED STORAGE SIZE GIGABYTE CALCULATOR
# This utility calculates the projected final file size in gigabytes (GB) based on bitrate metrics,
# duration in seconds, and standard storage conversion factors.
# [>] EXECUTING PROJECTED SIZE GIGABYTE COMPUTATION
def projected_size_gb(metrics: dict[str, Any]) -> float:
    """
    Computes the projected final file size in gigabytes (GB) from telemetry bitrate and duration metrics.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics, bitrate, and duration values.

    Returns:
        float: The rounded projected file size in gigabytes (GB).
    """
    rate_mbps = max(0.0, float(metrics.get("bitrate_mbps") or 0.0))
    seconds = max(0.0, float(metrics.get("total_seconds") or 0.0))
    return round((rate_mbps * 1_000_000 * seconds) / 8_589_934_592, 2)


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL SHRINK FACTOR CALCULATOR
# This utility extracts source and encoded bitrate metrics, computes the global compression shrink factor,
# and returns the rounded floating-point ratio with division-by-zero protection.
# [>] EXECUTING GLOBAL SHRINK FACTOR COMPUTATION
def calc_global_shrink_factor(m: dict[str, Any]) -> Any:
    """
    Computes the global compression shrink factor by comparing source bitrate to encoded bitrate.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, including source and target bitrates.

    Returns:
        Any: The rounded floating-point shrink factor ratio.
    """
    src_mbps = float(m.get("source_mbps") or 0.0)
    enc_mbps = float(m.get("bitrate_mbps") or 0.0)

    return round(src_mbps / (enc_mbps if enc_mbps > 0 else 1.0), 2)


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL PIXEL DATA RATIO CALCULATOR
# This utility computes the global pixel data ratio by evaluating encoded bitrate against source bitrate
# and normalizing by a scaling factor, returning the rounded floating-point ratio with division-by-zero protection.
# [>] EXECUTING GLOBAL PIXEL DATA RATIO COMPUTATION
def calc_global_pixel_data_ratio(m: dict[str, Any]) -> Any:
    """
    Computes the global pixel data ratio from bitrate metrics and normalization constants.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, including bitrates.

    Returns:
        Any: The rounded floating-point pixel data ratio.
    """
    return round(
        float(m.get("bitrate_mbps", 0.0)) / float(m.get("source_mbps") or 1.0) / 0.44, 2
    )


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL BITS PER PIXEL PER FRAME (BPPF) CALCULATOR
# Computes the bits-per-pixel-per-frame (bppf) ratio from execution telemetry and video stream metadata,
# supporting any target/source resolution with fallback resolution to source stream metadata and stream/target dimensions.
# [>] EXECUTING GLOBAL BPPF COMPUTATION
def calc_global_bppf(m: dict[str, Any]) -> Any:
    """
    Computes the global bits-per-pixel-per-frame (bppf) efficiency metric from execution telemetry and video stream data.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, stream data, and execution stats.

    Returns:
        Any: The rounded floating-point BPPF ratio, or 0.0 if dimensions, framerate, or bitrate are invalid.
    """
    # STREAM METADATA RESOLUTION & PREVIEW FALLBACK
    # Prefers preview stream metadata when present, falling back to source stream metadata if preview logs omit it.
    stream_data: Sequence[Any] | None = None
    for key in ("preview_video_stream_data", "source_video_stream_data"):
        candidate = m.get(key)
        if isinstance(candidate, Sequence) and not isinstance(candidate, (str, bytes)):
            stream_data = cast(Sequence[Any], candidate)
            break

    # RESOLUTION EXTRACTION & DYNAMIC FALLBACK
    # Reads WxH dimensions from index 3 of the resolved stream tuple when available, falling back to explicit
    # resolution fields (target_resolution / encode_resolution / resolution) or source stream dimensions if present.
    explicit_dims = (
        m.get("target_resolution") or m.get("encode_resolution") or m.get("resolution")
    )
    source_stream = m.get("source_video_stream_data")
    source_stream_sequence: Sequence[Any] | None = (
        cast(Sequence[Any], source_stream)
        if isinstance(source_stream, Sequence)
        and not isinstance(source_stream, (str, bytes))
        else None
    )
    source_dims: object | None = (
        source_stream_sequence[3]
        if source_stream_sequence is not None
        and len(source_stream_sequence) > 3
        and source_stream_sequence[3]
        else None
    )

    raw_dims = (
        stream_data[3]
        if stream_data is not None and len(stream_data) > 3 and stream_data[3]
        else (explicit_dims or source_dims)
    )
    if not raw_dims:
        return 0.0

    dims = str(raw_dims).strip().lower()
    if "x" not in dims:
        return 0.0

    try:
        # DIMENSION VALIDATION
        # Parses width and height for any resolution and rejects non-positive values.
        width, height = (int(part) for part in dims.split("x", 1))
        if width <= 0 or height <= 0:
            return 0.0

        # FRAMERATE RESOLUTION
        # Uses stream framerate at index 4 when available, otherwise falls back to execution telemetry fps or 23.976.
        fps = (
            float(stream_data[4])
            if stream_data is not None and len(stream_data) > 4 and stream_data[4]
            else float(m.get("execution_telemetry", [0, 0, 23.976, 0, 0])[2] or 23.976)
        )
        if fps <= 0:
            return 0.0

        # BITRATE CONVERSION & BPPF CALCULATION
        # Converts encoded kbps from execution_telemetry[3] to bps and normalizes by pixels per second.
        bitrate_kbps = float(m.get("execution_telemetry", [0, 0, 0, 0.0, 0])[3] or 0.0)
        bps = bitrate_kbps * 1000.0
        return round(bps / (width * height * fps), 4)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0.0


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL DEBLOCKING ALPHA PARAMETER EXTRACTOR
# This utility extracts deblocking filter configuration arrays from telemetry metrics dictionaries
# and returns the target deblocking alpha parameter integer with robust fallback handling.
# [>] EXECUTING GLOBAL DEBLOCK ALPHA EXTRACTION
def calc_global_deblock_alpha(m: dict[str, Any]) -> Any:
    """
    Extracts the deblocking filter alpha parameter from telemetry metrics.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and deblocking filter data.

    Returns:
        Any: The extracted deblocking alpha integer value, or 0 if unresolvable.
    """
    val: list[Any] | tuple[Any, ...] | None = m.get("deblocking_filter")
    if isinstance(val, (list, tuple)) and val:
        first: object = val[0]
        if isinstance(first, (int, float, str)):
            try:
                return int(first)
            except (ValueError, TypeError):
                pass

    return 0


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL DEBLOCKING BETA PARAMETER EXTRACTOR
# This utility extracts deblocking filter configuration arrays from telemetry metrics dictionaries
# and returns the target deblocking beta parameter integer with robust fallback handling.
# [>] EXECUTING GLOBAL DEBLOCK BETA EXTRACTION
def calc_global_deblock_beta(m: dict[str, Any]) -> Any:
    """
    Extracts the deblocking filter beta parameter from telemetry metrics.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and deblocking filter data.

    Returns:
        Any: The extracted deblocking beta integer value, or 0 if unresolvable.
    """
    val: list[Any] | tuple[Any, ...] | None = m.get("deblocking_filter")
    if isinstance(val, (list, tuple)) and len(val) >= 2:
        second: object = val[1]
        if isinstance(second, (int, float, str)):
            try:
                return int(second)
            except (ValueError, TypeError):
                pass

    return 0


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL SAO (SAMPLE ADAPTIVE OFFSET) STATUS EXTRACTOR
# This utility extracts sample adaptive offset configuration flags from telemetry metrics dictionaries
# and returns a boolean indicating whether SAO is enabled.
# [>] EXECUTING GLOBAL SAO STATUS EXTRACTION
def calc_global_sao_enabled(m: dict[str, Any]) -> Any:
    """
    Determines whether Sample Adaptive Offset (SAO) filtering is enabled from telemetry metrics.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and filtering configurations.

    Returns:
        Any: A boolean value (True/False) indicating SAO filter status based on configuration presence.
    """
    val = m.get("sao_enabled")
    if val is not None:
        return bool(val)

    return False


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL HIGH-FREQUENCY NOISE DETECTOR
# This utility evaluates psychovisual tuning parameters and quantization deltas from telemetry metrics dictionaries
# to determine whether significant high-frequency noise is present.
# [>] EXECUTING GLOBAL HIGH-FREQUENCY NOISE DETECTION
def calc_global_high_frequency_noise(m: dict[str, Any]) -> Any:
    """
    Detects the presence of high-frequency noise based on psychovisual tuning and QP delta metrics.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, psychovisual tuning, and QP deltas.

    Returns:
        Any: A boolean value (True/False) indicating whether high-frequency noise thresholds are exceeded.
    """
    return (
        float(m.get("psychovisual_tuning", [0, 0, 0.0, 0, 0])[2]) > 1.5
        and float(m.get("p_b_qp_delta", 0.0)) > 7.0
    )


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL HIGH-FREQUENCY LOSS DETECTOR
# This utility evaluates execution telemetry metrics and resolution-scaled bitrate limits from metrics dictionaries
# to determine whether high-frequency detail loss has occurred under tight bitrate constraints across any resolution.
# [>] EXECUTING GLOBAL HIGH-FREQUENCY LOSS DETECTION
def calc_global_high_frequency_loss(m: dict[str, Any]) -> Any:
    """
    Detects the presence of high-frequency detail loss based on execution telemetry indicators
    and resolution-scaled bitrate limits.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, execution data,
            bitrate values, and stream or target resolution metadata.

    Returns:
        Any: A boolean value (True/False) indicating whether high-frequency loss thresholds are met.
    """
    # STREAM METADATA & RESOLUTION EXTRACTION
    # Resolves stream metadata from preview or source streams and checks explicit resolution fields as fallbacks.
    stream_data: Sequence[Any] | None = None
    for key in ("preview_video_stream_data", "source_video_stream_data"):
        candidate = m.get(key)
        if isinstance(candidate, Sequence) and not isinstance(candidate, (str, bytes)):
            stream_data = cast(Sequence[Any], candidate)
            break

    source_stream = m.get("source_video_stream_data")
    source_stream_seq: Sequence[Any] | None = (
        cast(Sequence[Any], source_stream)
        if isinstance(source_stream, Sequence)
        and not isinstance(source_stream, (str, bytes))
        else None
    )
    source_dims = (
        source_stream_seq[3]
        if source_stream_seq is not None
        and len(source_stream_seq) > 3
        and source_stream_seq[3]
        else None
    )
    explicit_dims = (
        m.get("target_resolution") or m.get("encode_resolution") or m.get("resolution")
    )
    raw_dims = (
        stream_data[3]
        if stream_data is not None and len(stream_data) > 3 and stream_data[3]
        else (explicit_dims or source_dims)
    )

    # RESOLUTION-SCALED BITRATE THRESHOLD COMPUTATION
    # Scales the 720p (1280x720) 4.5 Mbps reference limit proportionally by pixel area for any resolution.
    bitrate_limit_mbps = 4.5
    if raw_dims:
        dims = str(raw_dims).strip().lower()
        if "x" in dims:
            try:
                width, height = (int(part) for part in dims.split("x", 1))
                if width > 0 and height > 0:
                    pixel_scale = (width * height) / (1280 * 720)
                    bitrate_limit_mbps = 4.5 * pixel_scale
            except (ValueError, TypeError, ZeroDivisionError):
                pass

    # HIGH-FREQUENCY LOSS THRESHOLD EVALUATION
    # Checks if the execution telemetry indicator exceeds 13.0 and bitrate falls below the resolution-scaled limit.
    return (
        float(m.get("execution_telemetry", [0, 0, 0, 0, 0.0])[4]) > 13.0
        and float(m.get("bitrate_mbps", 0.0)) < bitrate_limit_mbps
    )


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL HIGH LUMA VARIANCE DETECTOR
# This utility evaluates quantization deltas and psychovisual tuning parameters from telemetry metrics dictionaries
# to detect high luma variance conditions across encoded video frames.
# [>] EXECUTING GLOBAL HIGH LUMA VARIANCE DETECTION
def calc_global_high_luma_variance(m: dict[str, Any]) -> Any:
    """
    Detects high luma variance based on quantization delta parameters and psychovisual tuning metrics.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, QP deltas, and psychovisual tuning data.

    Returns:
        Any: A boolean value (True/False) indicating whether high luma variance thresholds are exceeded.
    """
    return (
        float(m.get("p_b_qp_delta", 0.0)) > 6.5
        and float(m.get("psychovisual_tuning", [0, 0, 0, 0, 0.0])[4]) > 1.0
    )


# TELEMETRY ANALYSIS SUBSYSTEM: INVALID BIT DEPTH DETECTOR
# This utility inspects encoder profile details from telemetry metrics dictionaries
# to verify whether the active bit depth configuration conforms to the expected 10-bit standard.
# [>] EXECUTING INVALID BIT DEPTH DETECTION
def calc_global_is_invalid_bit_depth(m: dict[str, Any]) -> Any:
    """
    Determines whether an invalid bit depth is configured based on encoder profile details.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and profile details.

    Returns:
        Any: A boolean value (True/False) indicating whether the profile lacks Main 10 support.
    """
    return "Main 10" not in str(
        m.get("encoder_profile_details", ["Unknown", "", ""])[0]
    )


# TELEMETRY ANALYSIS SUBSYSTEM: PERFORMANCE BOTTLENECK DETECTOR
# This utility extracts execution telemetry metrics from dictionaries and evaluates
# whether encoding performance falls below expected throughput thresholds.
# [>] EXECUTING PERFORMANCE BOTTLENECK DETECTION
def calc_global_is_performance_bottleneck(m: dict[str, Any]) -> Any:
    """
    Detects whether an encoding performance bottleneck has occurred based on execution telemetry framerate or speed metrics.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and execution data.

    Returns:
        Any: A boolean value (True/False) indicating whether a performance bottleneck is detected.
    """
    return float(m.get("execution_telemetry", [0, 0, 0.0, 0, 0])[2]) < 0.5


# TELEMETRY ANALYSIS SUBSYSTEM: TRANSPARENCY BOOST REQUIREMENT DETECTOR
# This utility extracts execution telemetry metrics from dictionaries and evaluates
# whether alpha channel or transparency metrics exceed target thresholds.
# [>] EXECUTING TRANSPARENCY BOOST REQUIREMENT DETECTION
def calc_global_needs_transparency_boost(m: dict[str, Any]) -> Any:
    """
    Determines whether a transparency boost is required based on execution telemetry indicators.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and execution data.

    Returns:
        Any: A boolean value (True/False) indicating whether the transparency boost threshold is exceeded.
    """
    return float(m.get("execution_telemetry", [0, 0, 0, 0, 0.0])[4]) > 15.9


# TELEMETRY ANALYSIS SUBSYSTEM: TRANSPARENCY DRIFT CALCULATOR
# This utility extracts chroma quantization parameter offsets from telemetry metrics dictionaries,
# computes the absolute magnitude of drift across offset channels, and returns the rounded floating-point sum.
# [>] EXECUTING TRANSPARENCY DRIFT COMPUTATION
def calc_global_transparency_drift(m: dict[str, Any]) -> Any:
    """
    Computes the transparency drift magnitude from chroma quantization parameter (QP) offsets.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and chroma QP offset data.

    Returns:
        Any: The rounded floating-point sum representing absolute transparency drift across offset channels.
    """
    return round(
        abs(float(m.get("chroma_qp_offsets", [0, 0])[0]))
        + abs(float(m.get("chroma_qp_offsets", [0, 0])[1])),
        2,
    )
