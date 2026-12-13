from typing import Any


# TELEMETRY ANALYSIS SUBSYSTEM: MODERN DIGITAL HDR BIT DENSITY STATUS EVALUATION
# This utility inspects bits-per-pixel-frame metrics from telemetry dictionaries
# to classify the video bit density status as LEAN, ARCHIVAL, or OVERKILL for Modern Digital HDR.
# [>] EXECUTING MODERN DIGITAL HDR BIT DENSITY STATUS EVALUATION
def calc_modern_digital_hdr_bit_density_status(m: dict[str, Any]) -> Any:
    """
    Classifies the bit density status of a Modern Digital HDR encode based on bits-per-pixel-frame parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and bits-per-pixel-frame (bppf) values.

    Returns:
        Any: A string status ("LEAN", "ARCHIVAL", or "OVERKILL") based on bppf thresholds.
    """
    # BIT DENSITY STATUS THRESHOLD EVALUATION
    # Evaluates the bppf metric against thresholds to determine whether the bit density is LEAN (< 0.12), ARCHIVAL (< 0.25), or OVERKILL.
    return (
        "LEAN"
        if float(m.get("bppf", 0.0)) < 0.12
        else "ARCHIVAL" if float(m.get("bppf", 0.0)) < 0.25 else "OVERKILL"
    )


# TELEMETRY ANALYSIS SUBSYSTEM: MODERN DIGITAL HDR BITRATE INEFFICIENCY DETECTOR
# This utility extracts the global shrink factor from telemetry metrics dictionaries
# and evaluates whether the compression ratio falls below archival efficiency thresholds.
# [>] EXECUTING MODERN DIGITAL HDR BITRATE INEFFICIENCY DETECTION
def calc_modern_digital_hdr_is_bitrate_inefficient(m: dict[str, Any]) -> Any:
    """
    Determines whether the encoding stream suffers from bitrate inefficiency based on the shrink factor.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, including the shrink factor.

    Returns:
        Any: A boolean value (True/False) indicating whether the shrink factor falls below the inefficiency threshold (< 4.0).
    """
    # SHRINK FACTOR EXTRACTION & INEFFICIENCY THRESHOLD EVALUATION
    # Retrieves the shrink factor metric from telemetry data and checks if it is less than 4.0.
    return float(m.get("shrink_factor", 0.0)) < 4.0


# TELEMETRY ANALYSIS SUBSYSTEM: MODERN DIGITAL HDR PULSING RISK DETECTOR
# This utility extracts quantization parameter deltas from telemetry metrics dictionaries
# and evaluates whether compression variability introduces a risk of visual pulsing artifacts.
# [>] EXECUTING MODERN DIGITAL HDR PULSING RISK DETECTION
def calc_modern_digital_hdr_is_pulsing_risk(m: dict[str, Any]) -> Any:
    """
    Determines whether a visual pulsing risk is present based on quantization delta parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and QP delta values.

    Returns:
        Any: A boolean value (True/False) indicating whether the QP delta exceeds the pulsing risk threshold (> 5.5).
    """
    # QP DELTA EXTRACTION & PULSING RISK THRESHOLD EVALUATION
    # Retrieves the p_b_qp_delta metric from telemetry data and checks if it exceeds 5.5.
    return float(m.get("p_b_qp_delta", 0.0)) > 5.5


# TELEMETRY ANALYSIS SUBSYSTEM: PSYCHOVISUAL BOOST TRIGGER EVALUATION
# This utility evaluates quantization parameter metrics from telemetry dictionaries
# to determine whether compression adjustments warrant triggering a psychovisual boost.
# [>] EXECUTING PSYCHOVISUAL BOOST TRIGGER EVALUATION
def calc_modern_digital_hdr_trigger_psy_boost(m: dict[str, Any]) -> Any:
    """
    Determines whether a psychovisual boost should be triggered based on quantization delta parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and QP delta values.

    Returns:
        Any: A boolean value (True/False) indicating whether the QP delta exceeds the psychovisual trigger threshold (> 5.0).
    """
    # PSYCHOVISUAL BOOST THRESHOLD EVALUATION
    # Retrieves the p_b_qp_delta metric from telemetry data and checks if it exceeds the 5.0 trigger threshold.
    return float(m.get("p_b_qp_delta", 0.0)) > 5.0


# TELEMETRY ANALYSIS SUBSYSTEM: QUANTIZATION GROUP TIGHTENING TRIGGER EVALUATION
# This utility inspects bitrate metrics and high-frequency noise flags from telemetry dictionaries
# to determine whether quantization group tightening should be triggered.
# [>] EXECUTING QUANTIZATION GROUP TIGHTENING TRIGGER EVALUATION
def calc_modern_digital_hdr_trigger_qg_tightening(m: dict[str, Any]) -> Any:
    """
    Determines whether quantization group tightening should be triggered based on bitrate and high-frequency noise parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, bitrate, and noise flags.

    Returns:
        Any: A boolean value (True/False) indicating whether bitrate exceeds 12.0 Mbps and high-frequency noise is detected.
    """
    # QG TIGHTENING CONDITIONS EVALUATION
    # Checks if the bitrate exceeds 12.0 Mbps and high_frequency_noise is explicitly True.
    return (
        float(m.get("bitrate_mbps", 0.0)) > 12.0
        and m.get("high_frequency_noise") is True
    )


# TELEMETRY ANALYSIS SUBSYSTEM: STORAGE BLOAT TRIGGER EVALUATION
# This utility inspects projected file size, total duration, and transfer rate metrics from telemetry dictionaries
# to determine whether storage bloat conditions are met.
# [>] EXECUTING STORAGE BLOAT TRIGGER EVALUATION
def calc_modern_digital_hdr_trigger_storage_bloat(m: dict[str, Any]) -> Any:
    """
    Determines whether storage bloat is triggered based on projected size, duration, or data rate parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, projected size, duration, and rate.

    Returns:
        Any: A boolean value (True/False) indicating whether storage bloat conditions are met.
    """
    # STORAGE BLOAT CONDITIONS EVALUATION
    # Checks if projected size exceeds 2.5 GB while total duration is less than 1800 seconds, or if mb_per_min exceeds 120.0.
    return (
        float(m.get("projected_size_gb", 0.0)) > 2.5
        and float(m.get("total_seconds", 0.0)) < 1800
        or float(m.get("mb_per_min", 0.0)) > 120.0
    )


# TELEMETRY ANALYSIS SUBSYSTEM: PLACEBO ENCODE TRIGGER EVALUATION
# This utility inspects pixel data ratio and shrink factor metrics from telemetry dictionaries
# to determine whether placebo encode conditions are met.
# [>] EXECUTING PLACEBO ENCODE TRIGGER EVALUATION
def calc_modern_digital_hdr_trigger_placebo_encode(m: dict[str, Any]) -> Any:
    """
    Determines whether a placebo encode is triggered based on pixel data ratio and shrink factor parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, pixel data ratio, and shrink factor.

    Returns:
        Any: A boolean value (True/False) indicating whether placebo encode conditions are met.
    """
    # PLACEBO ENCODE CONDITIONS EVALUATION
    # Checks if the pixel data ratio exceeds 1.1 and the shrink factor is less than 3.0.
    return (
        float(m.get("pixel_data_ratio", 0.0)) > 1.1
        and float(m.get("shrink_factor", 0.0)) < 3.0
    )


# TELEMETRY ANALYSIS SUBSYSTEM: SAMPLE ADAPTIVE OFFSET KILL TRIGGER EVALUATION
# This utility inspects Sample Adaptive Offset (SAO) configuration flags from telemetry dictionaries
# to determine whether SAO kill conditions are met.
# [>] EXECUTING SAO KILL TRIGGER EVALUATION
def calc_modern_digital_hdr_trigger_sao_kill(m: dict[str, Any]) -> Any:
    """
    Determines whether Sample Adaptive Offset (SAO) kill should be triggered based on configuration parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and SAO flags.

    Returns:
        Any: A boolean value (True/False) indicating whether SAO kill is triggered.
    """
    # SAO KILL CONDITION EVALUATION
    # Checks if the sao_enabled flag is explicitly set to True.
    return m.get("sao_enabled") is True


# TELEMETRY ANALYSIS SUBSYSTEM: CHROMA PRECISION TRIGGER EVALUATION
# This utility inspects transparency drift metrics from telemetry dictionaries
# to determine whether chroma precision adjustments should be triggered.
# [>] EXECUTING CHROMA PRECISION TRIGGER EVALUATION
def calc_modern_digital_hdr_trigger_chroma_precision(m: dict[str, Any]) -> Any:
    """
    Determines whether chroma precision adjustments should be triggered based on transparency drift parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and transparency drift values.

    Returns:
        Any: A boolean value (True/False) indicating whether transparency drift exceeds 2.5.
    """
    # CHROMA PRECISION THRESHOLD EVALUATION
    # Retrieves the transparency drift metric from telemetry data and checks if it exceeds 2.5.
    return float(m.get("transparency_drift", 0.0)) > 2.5


# TELEMETRY ANALYSIS SUBSYSTEM: DARK SCENE CRUSH TRIGGER EVALUATION
# This utility inspects execution telemetry arrays and bitrate metrics from telemetry dictionaries
# to determine whether dark scene crush mitigation should be triggered.
# [>] EXECUTING DARK SCENE CRUSH TRIGGER EVALUATION
def calc_modern_digital_hdr_trigger_dark_scene_crush(m: dict[str, Any]) -> Any:
    """
    Determines whether dark scene crush is triggered based on execution telemetry parameters and bitrate.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, execution telemetry arrays, and bitrate.

    Returns:
        Any: A boolean value (True/False) indicating whether dark scene crush conditions are met.
    """
    # DARK SCENE CRUSH CONDITIONS EVALUATION
    # Checks if the 5th metric in execution_telemetry exceeds 18.0 and the bitrate is below 6.0 Mbps.
    return (
        float(m.get("execution_telemetry", [0, 0, 0, 0, 0.0])[4]) > 18.0
        and float(m.get("bitrate_mbps", 0.0)) < 6.0
    )
