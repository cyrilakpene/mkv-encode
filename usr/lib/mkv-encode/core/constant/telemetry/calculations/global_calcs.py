from typing import Any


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
    # FRAME STATISTICS EXTRACTION
    # Retrieves B-frame and P-frame statistical arrays from the metrics dictionary.
    bframe_stats = metrics.get("bframe_stats")
    pframe_stats = metrics.get("pframe_stats")

    # AVAILABILITY CHECK & DELTA COMPUTATION
    # Validates that both frame statistics exist, extracts their respective QP values, and computes the rounded delta.
    if bframe_stats and pframe_stats:
        return round(float(bframe_stats[1]) - float(pframe_stats[1]), 2)

    # FALLBACK DEFAULT RETURN
    # Returns 0.0 if either frame statistic set is unavailable or missing.
    return 0.0


# TELEMETRY ANALYSIS SUBSYSTEM: BITRATE CONVERSION & MEGABIT-PER-SECOND NORMALIZER
# This utility extracts execution telemetry metrics, accesses raw bitrate indicators,
# converts kilobit values into megabits per second (Mbps), and returns the rounded floating-point rate.
# [>] EXECUTING BITRATE MBPS COMPUTATION
def bitrate_mbps(metrics: dict[str, Any]) -> float:
    """
    Computes the encoding bitrate in megabits per second (Mbps) from execution telemetry metrics.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics and execution data.

    Returns:
        float: The rounded bitrate in Mbps, or 0.0 if execution telemetry is unavailable.
    """
    # EXECUTION TELEMETRY CHECK & BITRATE CONVERSION
    # Validates the presence of execution telemetry, extracts the raw bitrate element, converts kilobits to megabits, and rounds to two decimal places.
    return (
        round(float(metrics["execution_telemetry"][3]) / 1000, 2)
        if metrics.get("execution_telemetry")
        else 0.0
    )


# TELEMETRY ANALYSIS SUBSYSTEM: SOURCE BITRATE MEGABIT-PER-SECOND CONVERSION
# This utility extracts raw source bitrates from telemetry metrics dictionaries, normalizes the bit value,
# converts bits per second into megabits per second (Mbps), and returns the rounded floating-point rate.
# [>] EXECUTING SOURCE BITRATE MBPS COMPUTATION
def source_mbps(metrics: dict[str, Any]) -> float:
    """
    Computes the source bitrate in megabits per second (Mbps) from raw telemetry metrics.

    Args:
        metrics (dict[str, Any]): A dictionary containing encoding telemetry metrics and raw bit values.

    Returns:
        float: The rounded source bitrate in Mbps.
    """
    # RAW SOURCE BITRATE EXTRACTION & CONVERSION
    # Retrieves the raw source bits per second from the metrics dictionary, defaulting to zero if absent,
    # converts the integer value into megabits per second, and rounds to two decimal places.
    return round(int(metrics.get("source_bps_raw") or 0) / 1_000_000, 2)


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
    # DURATION STRING EXTRACTION & VALIDATION
    # Retrieves preview or source duration raw strings, falling back to a zero timestamp if absent.
    duration_raw = (
        metrics.get("preview_duration_raw")
        or metrics.get("source_duration_raw")
        or "00:00:00.0"
    )

    # TYPE & FORMAT VALIDATION
    # Verifies that the duration value is a non-empty string containing standard time colon separators.
    if not isinstance(duration_raw, str):
        return 0.0
    if ":" not in duration_raw:
        return 0.0

    # TIME COMPONENT SPLITTING
    # Splits the duration string into hours, minutes, and seconds components; ensures exact triplet length.
    parts = duration_raw.split(":")
    if len(parts) != 3:
        return 0.0

    try:
        # SECONDS ACCUMULATION & ROUNDING
        # Multiplies each time component by its respective multiplier (3600, 60, 1), sums them up, and rounds to two decimal places.
        return round(
            sum(x * float(value) for x, value in zip([3600, 60, 1], parts)),
            2,
        )
    except (TypeError, ValueError):
        # DEFENSIVE TYPE EXCEPTION HANDLING
        # Catches unexpected type or value conversion errors during float parsing and safely returns 0.0.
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
    # EXECUTION TELEMETRY EXTRACTION & VALIDATION
    # Retrieves execution telemetry from the metrics dictionary and validates its presence.
    execution_telemetry = metrics.get("execution_telemetry")
    if not execution_telemetry:
        return 0.0

    # BITRATE CONVERSION & ROUNDING
    # Extracts the bitrate metric element, converts kilobits per second to megabits per second, and rounds to two decimal places.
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
    # EXECUTION TELEMETRY EXTRACTION & VALIDATION
    # Retrieves execution telemetry from the metrics dictionary and validates its presence.
    execution_telemetry = metrics.get("execution_telemetry")
    if not execution_telemetry:
        return 0.0

    # THROUGHPUT CONVERSION & ROUNDING
    # Extracts the bitrate metric element, converts units into megabytes per minute, and rounds to two decimal places.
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
    # BITRATE, DURATION EXTRACTION & PROJECTED SIZE COMPUTATION
    # Retrieves bitrate and total seconds from metrics, computes storage size across conversion factors, and rounds to two decimal places.
    return round(
        (
            float(metrics.get("bitrate_mbps", 0.0))
            - 1_000_000
            - float(metrics.get("total_seconds", 0.0))
        )
        / 8_589_934_592,
        2,
    )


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
    # BITRATE METRIC EXTRACTION & NORMALIZATION
    # Retrieves source and encoded bitrate metrics from the metrics dictionary, defaulting to 0.0 if missing.
    source_mbps = float(m.get("source_mbps") or 0.0)
    bitrate_mbps = float(m.get("bitrate_mbps") or 0.0)

    # SHRINK FACTOR COMPUTATION & DIVISION-BY-ZERO PROTECTION
    # Divides the source bitrate by the active bitrate (safeguarding against zero divisors), and rounds to two decimal places.
    return round(source_mbps / (bitrate_mbps if bitrate_mbps > 0 else 1.0), 2)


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
    # PIXEL DATA RATIO COMPUTATION & NORMALIZATION
    # Retrieves bitrate metrics, divides encoded bitrate by source bitrate (safeguarding against zero divisors),
    # applies the pixel scaling factor (0.44), and rounds to two decimal places.
    return round(
        float(m.get("bitrate_mbps", 0.0)) / float(m.get("source_mbps") or 1.0) / 0.44, 2
    )


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL BITS PER PIXEL PER FRAME (BPPF) CALCULATOR
# This utility computes the bits-per-pixel-per-frame (bppf) ratio from execution telemetry and video stream data,
# parsing resolution dimensions and framerates with robust division and validation checks.
# [>] EXECUTING GLOBAL BPPF COMPUTATION
def calc_global_bppf(m: dict[str, Any]) -> Any:
    """
    Computes the global bits-per-pixel-per-frame (bppf) efficiency metric from execution telemetry and video stream data.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, stream data, and execution stats.

    Returns:
        Any: The rounded floating-point BPPF ratio, or 0.0 if stream data dimensions are invalid.
    """
    # STREAM DIMENSION VALIDATION & BPPF COMPUTATION
    # Verifies that an 'x' dimension separator exists within the preview video stream data;
    # extracts bitrate, parses resolution width and height, extracts framerate, and calculates the normalized BPPF metric.
    return (
        round(
            float(m.get("execution_telemetry", [0, 0, 0, 0.0, 0])[3])
            - 1000
            / (
                int(
                    m.get("preview_video_stream_data", [0, 0, 0, "1x1"])[3].split("x")[
                        0
                    ]
                )
                - int(
                    m.get("preview_video_stream_data", [0, 0, 0, "1x1"])[3].split("x")[
                        1
                    ]
                )
                - float(m.get("execution_telemetry", [0, 0, 23.976, 0, 0])[2] or 1.0)
            ),
            4,
        )
        if "x" in str(m.get("preview_video_stream_data", [0, 0, 0, ""])[3])
        else 0.0
    )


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
    # DEBLOCKING FILTER VALUE EXTRACTION & VALIDATION
    # Retrieves the deblocking filter entry from metrics and verifies its structure before extraction.
    val: list[Any] | tuple[Any, ...] | None = m.get("deblocking_filter")
    if isinstance(val, (list, tuple)) and val:
        first: object = val[0]
        if isinstance(first, (int, float, str)):
            try:
                return int(first)
            except (ValueError, TypeError):
                pass

    # FALLBACK DEFAULT RETURN
    # Returns 0 if the deblocking filter data is unavailable or missing.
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
    # DEBLOCKING FILTER VALUE EXTRACTION & VALIDATION
    # Retrieves the deblocking filter entry from metrics and verifies its structure before extraction.
    val: list[Any] | tuple[Any, ...] | None = m.get("deblocking_filter")
    if isinstance(val, (list, tuple)) and len(val) >= 2:
        second: object = val[1]
        if isinstance(second, (int, float, str)):
            try:
                return int(second)
            except (ValueError, TypeError):
                pass

    # FALLBACK DEFAULT RETURN
    # Returns 0 if the deblocking filter data is unavailable or missing.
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
    # SAO FLAG EXTRACTION & BOOLEAN NORMALIZATION
    # Retrieves the sao_enabled key or filter flag from the metrics dictionary and evaluates its boolean state.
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
    # PSYCHOVISUAL TUNING & QP DELTA EVALUATION
    # Extracts the psychovisual tuning parameter at index 2 and compares it against the threshold (> 1.5),
    # then verifies that the p_b_qp_delta exceeds the upper bound (> 7.0).
    return (
        float(m.get("psychovisual_tuning", [0, 0, 0.0, 0, 0])[2]) > 1.5
        and float(m.get("p_b_qp_delta", 0.0)) > 7.0
    )


# TELEMETRY ANALYSIS SUBSYSTEM: GLOBAL HIGH-FREQUENCY LOSS DETECTOR
# This utility evaluates execution telemetry metrics and encoded bitrates from metrics dictionaries
# to determine whether high-frequency detail loss has occurred under tight bitrate constraints.
# [>] EXECUTING GLOBAL HIGH-FREQUENCY LOSS DETECTION
def calc_global_high_frequency_loss(m: dict[str, Any]) -> Any:
    """
    Detects the presence of high-frequency detail loss based on execution telemetry indicators and bitrate limits.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, execution data, and bitrate values.

    Returns:
        Any: A boolean value (True/False) indicating whether high-frequency loss thresholds are met.
    """
    # EXECUTION TELEMETRY & BITRATE THRESHOLD EVALUATION
    # Extracts the telemetry indicator at index 4 and checks if it exceeds 13.0,
    # and verifies that the active bitrate is below the 4.5 Mbps limit.
    return (
        float(m.get("execution_telemetry", [0, 0, 0, 0, 0.0])[4]) > 13.0
        and float(m.get("bitrate_mbps", 0.0)) < 4.5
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
    # QP DELTA & PSYCHOVISUAL TUNING THRESHOLD EVALUATION
    # Extracts the p_b_qp_delta and checks if it exceeds 6.5,
    # and validates that the psychovisual tuning metric at index 4 is greater than 1.0.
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
    # ENCODER PROFILE DETAILS EXTRACTION & VALIDATION
    # Retrieves the encoder profile details array from metrics and checks if 'Main 10' is absent from the primary profile string.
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
    # EXECUTION TELEMETRY EXTRACTION & THRESHOLD EVALUATION
    # Retrieves the telemetry array from metrics, extracts the metric value at index 2,
    # and compares it against the threshold (< 0.5) to identify performance degradation.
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
    # EXECUTION TELEMETRY EXTRACTION & THRESHOLD EVALUATION
    # Retrieves the telemetry array from metrics, extracts the metric value at index 4,
    # and checks if it exceeds the transparency threshold (> 15.9).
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
    # CHROMA QP OFFSETS EXTRACTION & ABSOLUTE SUMMATION
    # Retrieves the chroma QP offset array from metrics, calculates the absolute values of the offsets at indices 0 and 1,
    # sums them together, and rounds the result to two decimal places.
    return round(
        abs(float(m.get("chroma_qp_offsets", [0, 0])[0]))
        + abs(float(m.get("chroma_qp_offsets", [0, 0])[1])),
        2,
    )


# TELEMETRY ANALYSIS SUBSYSTEM: MODERN DIGITAL HDR BIT DENSITY STATUS CLASSIFIER
# This utility extracts the bits-per-pixel-per-frame (bppf) metric from telemetry data
# and categorizes the encoding profile bit density into LEAN, ARCHIVAL, or OVERKILL tiers.
# [>] EXECUTING MODERN DIGITAL HDR BIT DENSITY STATUS CLASSIFICATION
def calc_modern_digital_hdr_bit_density_status(m: dict[str, Any]) -> Any:
    """
    Classifies the digital HDR bit density status based on the bits-per-pixel-per-frame (bppf) metric.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, including the bppf value.

    Returns:
        Any: A string status indicator ("LEAN", "ARCHIVAL", or "OVERKILL") representing the bit density tier.
    """
    # BPPF METRIC EXTRACTION & THRESHOLD CLASSIFICATION
    # Retrieves the bppf metric from telemetry data, evaluates it against defined density thresholds (< 0.12, < 0.25),
    # and returns the corresponding tier string.
    return (
        "LEAN"
        if float(m.get("bppf", 0.0)) < 0.12
        else "ARCHIVAL" if float(m.get("bppf", 0.0)) < 0.25 else "OVERKILL"
    )
