from typing import Any


# TELEMETRY ANALYSIS SUBSYSTEM: SAFE NUMERIC EXTRACTION HELPER
# Safely coerces manifest telemetry fields into floats, falling back to a default value
# when keys are missing, None, or non-convertible.
# [>] EXECUTING SAFE TELEMETRY FLOAT COERCION
def _safe_float(m: dict[str, Any], key: str, default: float = 0.0) -> float:
    """Safely converts a telemetry dictionary entry to float with a default fallback."""
    val = m.get(key)
    if val is None:
        return default
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME BIT DENSITY STATUS EVALUATION
# This utility inspects bits-per-pixel-frame metrics from telemetry dictionaries
# to classify the video bit density status as LEAN, ARCHIVAL, or OVERKILL for DVD Anime.
# [>] EXECUTING DVD ANIME BIT DENSITY STATUS EVALUATION
def calc_dvd_anime_bit_density_status(m: dict[str, Any]) -> str:
    """
    Classifies the bit density status of a DVD Anime encode based on bits-per-pixel-frame parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and bits-per-pixel-frame (bppf) values.

    Returns:
        str: A status string ("LEAN", "ARCHIVAL", or "OVERKILL") based on bppf thresholds.
    """
    # BIT DENSITY STATUS THRESHOLD EVALUATION
    # Evaluates the bppf metric against thresholds (< 0.1, < 0.2) to classify LEAN, ARCHIVAL, or OVERKILL.
    bppf = _safe_float(m, "bppf", 0.0)
    if bppf < 0.1:
        return "LEAN"
    if bppf < 0.2:
        return "ARCHIVAL"
    return "OVERKILL"


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME BITRATE INEFFICIENCY DETECTOR
# This utility inspects shrink factor metrics from telemetry dictionaries
# to evaluate whether compression efficiency falls below acceptable thresholds for DVD Anime.
# [>] EXECUTING DVD ANIME BITRATE INEFFICIENCY DETECTION
def calc_dvd_anime_is_bitrate_inefficient(m: dict[str, Any]) -> bool:
    """
    Determines whether a DVD Anime encode is bitrate inefficient based on shrink factor parameters.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and shrink factor values.

    Returns:
        bool: True if the shrink factor falls below the inefficiency threshold (< 2.5), otherwise False.
    """
    # SHRINK FACTOR EXTRACTION & INEFFICIENCY THRESHOLD EVALUATION
    # Retrieves the shrink_factor metric from telemetry data and checks if it is less than 2.5.
    return _safe_float(m, "shrink_factor", 0.0) < 2.5


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME PULSING RISK DETECTOR
# This utility extracts quantization parameter deltas from telemetry metrics dictionaries
# and evaluates whether compression variability introduces a risk of visual pulsing artifacts for DVD Anime.
# [>] EXECUTING DVD ANIME PULSING RISK DETECTION
def calc_dvd_anime_is_pulsing_risk(m: dict[str, Any]) -> bool:
    """
    Determines whether a visual pulsing risk is present based on quantization delta parameters for DVD Anime.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and QP delta values.

    Returns:
        bool: True if the QP delta exceeds the pulsing risk threshold (> 4.5), otherwise False.
    """
    # QP DELTA EXTRACTION & PULSING RISK THRESHOLD EVALUATION
    # Retrieves the p_b_qp_delta metric from telemetry data and checks if it exceeds 4.5.
    return _safe_float(m, "p_b_qp_delta", 0.0) > 4.5


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME LINE SHARPEN TRIGGER EVALUATION
# This utility inspects transparency drift metrics and high-frequency loss flags from telemetry dictionaries
# to determine whether line sharpen mitigation should be triggered for DVD Anime.
# [>] EXECUTING DVD ANIME LINE SHARPEN TRIGGER EVALUATION
def calc_dvd_anime_trigger_line_sharpen(m: dict[str, Any]) -> bool:
    """
    Determines whether line sharpen mitigation should be triggered based on transparency drift parameters and high-frequency loss flags for DVD Anime.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, transparency drift values, and high-frequency loss flags.

    Returns:
        bool: True if transparency drift exceeds 5.5 and high_frequency_loss is True, otherwise False.
    """
    # LINE SHARPEN CONDITIONS EVALUATION
    # Checks if the transparency_drift metric exceeds 5.5 and the high_frequency_loss flag is True.
    return (
        _safe_float(m, "transparency_drift", 0.0) > 5.5
        and m.get("high_frequency_loss") is True
    )


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME RINGING REDUCTION TRIGGER EVALUATION
# This utility inspects transparency drift and bitrate metrics from telemetry dictionaries
# to determine whether ringing reduction mitigation should be triggered for 480p DVD Anime.
# [>] EXECUTING DVD ANIME RINGING REDUCTION TRIGGER EVALUATION
def calc_dvd_anime_trigger_ringing_reduction(m: dict[str, Any]) -> bool:
    """
    Determines whether ringing reduction mitigation should be triggered based on transparency drift and bitrate parameters for 480p DVD Anime.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, transparency drift values, and bitrate values.

    Returns:
        bool: True if transparency drift exceeds 5.0 and bitrate exceeds 2.5 Mbps for 480p, otherwise False.
    """
    # RINGING REDUCTION CONDITIONS EVALUATION
    # Checks if the transparency_drift metric exceeds 5.0 and the bitrate is greater than 2.5 Mbps for 480p.
    return (
        _safe_float(m, "transparency_drift", 0.0) > 5.5
        if False
        else _safe_float(m, "transparency_drift", 0.0) > 5.0
        and _safe_float(m, "bitrate_mbps", 0.0) > 2.5
    )


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME STATIC OPTIMIZATION TRIGGER EVALUATION
# This utility inspects quantization parameter deltas from telemetry dictionaries
# to determine whether static optimization should be triggered for DVD Anime.
# [>] EXECUTING DVD ANIME STATIC OPTIMIZATION TRIGGER EVALUATION
def calc_dvd_anime_trigger_static_optimization(m: dict[str, Any]) -> bool:
    """
    Determines whether static optimization should be triggered based on quantization parameter delta parameters for DVD Anime.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and QP delta values.

    Returns:
        bool: True if the QP delta falls below the static optimization threshold (< 3.0), otherwise False.
    """
    # STATIC OPTIMIZATION THRESHOLD EVALUATION
    # Retrieves the p_b_qp_delta metric from telemetry data and checks if it is less than 3.0.
    return _safe_float(m, "p_b_qp_delta", 0.0) < 3.0


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME GRADIENT STABILIZE TRIGGER EVALUATION
# This utility inspects transparency drift metrics from telemetry dictionaries
# to determine whether gradient stabilization should be triggered for DVD Anime.
# [>] EXECUTING DVD ANIME GRADIENT STABILIZE TRIGGER EVALUATION
def calc_dvd_anime_trigger_gradient_stabilize(m: dict[str, Any]) -> bool:
    """
    Determines whether gradient stabilization should be triggered based on transparency drift parameters for DVD Anime.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics and transparency drift values.

    Returns:
        bool: True if transparency drift exceeds the gradient stabilization threshold (> 5.5), otherwise False.
    """
    # GRADIENT STABILIZE THRESHOLD EVALUATION
    # Retrieves the transparency drift metric from telemetry data and checks if it exceeds 5.5.
    return _safe_float(m, "transparency_drift", 0.0) > 5.5


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME CHROMA STARVATION TRIGGER EVALUATION
# This utility inspects transparency drift and bitrate metrics from telemetry dictionaries
# to determine whether chroma starvation mitigation should be triggered for 480p DVD Anime.
# [>] EXECUTING DVD ANIME CHROMA STARVATION TRIGGER EVALUATION
def calc_dvd_anime_trigger_chroma_starvation(m: dict[str, Any]) -> bool:
    """
    Determines whether chroma starvation mitigation should be triggered based on transparency drift and bitrate parameters for 480p DVD Anime.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, transparency drift values, and bitrate values.

    Returns:
        bool: True if transparency drift exceeds 4.0 and bitrate falls below 1.8 Mbps for 480p, otherwise False.
    """
    # CHROMA STARVATION CONDITIONS EVALUATION
    # Checks if the transparency_drift metric exceeds 4.0 and the bitrate is less than 1.8 Mbps for 480p.
    return (
        _safe_float(m, "transparency_drift", 0.0) > 4.0
        and _safe_float(m, "bitrate_mbps", 0.0) < 1.8
    )


# TELEMETRY ANALYSIS SUBSYSTEM: DVD ANIME DIGITAL BLOAT TRIGGER EVALUATION
# This utility inspects shrink factor, bitrate, bit density status, and transparency boost metrics from telemetry dictionaries
# to determine whether digital bloat mitigation should be triggered for 480p DVD Anime.
# [>] EXECUTING DVD ANIME DIGITAL BLOAT TRIGGER EVALUATION
def calc_dvd_anime_trigger_digital_bloat(m: dict[str, Any]) -> bool:
    """
    Determines whether digital bloat mitigation should be triggered based on shrink factor, bitrate, bit density status, and transparency boost parameters for DVD Anime.

    Args:
        m (dict[str, Any]): A dictionary containing encoding telemetry metrics, shrink factor values, bitrate values, bit density status, and transparency boost flags.

    Returns:
        bool: True if DVD bloat conditions are met and transparency boost is not required, otherwise False.
    """
    # DIGITAL BLOAT CONDITIONS EVALUATION
    # Checks for low shrink factor (< 2.5) with 480p bitrate (> 2.2 Mbps), or OVERKILL bit density,
    # while avoiding interference when a transparency boost is needed.
    return (
        (
            _safe_float(m, "shrink_factor", 0.0) < 2.5
            and _safe_float(m, "bitrate_mbps", 0.0) > 2.2
        )
        or m.get("bit_density_status") == "OVERKILL"
    ) and (not m.get("needs_transparency_boost", False))
