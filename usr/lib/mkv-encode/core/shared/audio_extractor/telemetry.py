from typing import Any

from .constants import probe_file_vitals, ProbeScope, bins  # type: ignore[import-not-found]


# AUDIO PROCESSING SUBSYSTEM: ASSET RECORD COMPILATION & FORENSIC TELEMETRY PROBING
# This utility executes targeted forensic scans of newly created media assets, extracts audio stream
# vitals, and compiles structured asset metadata records.
# [>] EXECUTING ASSET RECORD COMPILATION
def compile_asset_record(
    context: dict[str, Any], output_path: str, idx: int, lang: str, task: dict[str, Any]
) -> dict[str, Any]:
    """
    Executes a targeted forensic scan of the newly created asset and compiles telemetry.

    Args:
        context (dict[str, Any]): The execution context dictionary required for probing.
        output_path (str): The file path of the compiled media asset.
        idx (int): The index identifier for the asset track.
        lang (str): The language code associated with the asset.
        task (dict[str, Any]): The task configuration dictionary providing fallback metadata.

    Returns:
        dict[str, Any]: A compiled dictionary containing asset metadata and telemetry vitals.
    """
    # FORENSIC FILE PROBING & TELEMETRY EXTRACTION
    # Executes a forensic scan of the asset file using audio scope probing to retrieve stream vitals.
    telemetry = probe_file_vitals(output_path, context, bins, ProbeScope.AUDIO)

    # PRIMARY AUDIO STREAM RESOLUTION
    # Extracts the first available audio stream dictionary from telemetry data, defaulting to an empty dictionary.
    t_stream: dict[str, Any] = (
        telemetry.get("audio_streams", [{}])[0]
        if telemetry.get("audio_streams")
        else {}
    )

    # ASSET RECORD CONSTRUCTION & METADATA MAPPING
    # Compiles and returns a structured record combining probed vitals with fallback task parameters.
    return {
        "path": output_path,
        "index": idx,
        "language": lang.lower(),
        "format": (t_stream.get("format") or task.get("format")),
        "codec": t_stream.get("codec") or task.get("codec"),
        "duration": t_stream.get("duration") or telemetry.get("duration"),
        "channels": t_stream.get("channels") or task.get("channels"),
        "layout": t_stream.get("layout") or task.get("layout"),
        "sampling_rate": t_stream.get("sampling_rate") or task.get("sampling_rate"),
        "bit_depth": t_stream.get("bit_depth") or task.get("bit_depth"),
        "bitrate": t_stream.get("bitrate") or task.get("bitrate"),
        "compression_mode": t_stream.get("compression_mode")
        or task.get("compression_mode"),
        "is_dolby": t_stream.get("is_dolby", False),
        "is_dts": t_stream.get("is_dts", False),
    }
