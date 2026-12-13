from typing import Any


# SUBTITLE PROCESSING SUBSYSTEM: SUBTITLE ASSET RECORD COMPILATION
# This utility synchronizes metadata and compiles standardized subtitle asset records
# from task definitions and output paths.
# [>] EXECUTING SUBTITLE ASSET RECORD COMPILATION
def compile_asset_record(
    output_path: str, idx: int, task: dict[str, Any]
) -> dict[str, Any]:
    """
    Synchronizes metadata and compiles the standardized subtitle asset record.

    Args:
        output_path (str): The file path of the compiled subtitle asset.
        idx (int): The stream index identifier for the subtitle track.
        task (dict[str, Any]): The task configuration dictionary providing subtitle metadata.

    Returns:
        dict[str, Any]: A compiled dictionary containing standardized subtitle asset metadata.
    """
    # SUBTITLE ASSET RECORD CONSTRUCTION & METADATA MAPPING
    # Compiles and returns a structured record mapping file paths, stream indices, and task-defined metadata.
    return {
        "path": output_path,
        "index": idx,
        "language": task.get("language", "und").lower(),
        "title": task.get("title", ""),
        "is_forced": task.get("is_forced", False),
        "is_sdh": task.get("is_sdh", False),
        "format": task.get("format"),
        "bitrate": task.get("bitrate"),
        "frame_rate": task.get("frame_rate"),
        "count_of_elements": task.get("count_of_elements", 0),
        "compression_mode": task.get("compression_mode", "text"),
    }
