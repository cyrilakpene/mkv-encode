import os
from pathlib import Path
from typing import Callable


from .constants import preview_log_path  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: WORKSPACE PREPARATION & RAM-DISK STAGING
# This utility initializes volatile RAM-disk scratchpads, computes temporal segment durations,
# and resolves dynamic log destination paths for encoding and preview pipelines.
# [>] EXECUTING WORKSPACE PREPARATION
def prepare_workspace(
    ram_disk: str = "/tmp/mkv_encode_ram",
    output_dir: Path | str | None = None,
    start_time: int = 0,
    end_time: int = 0,
    my_preview_callable: Callable[[], str] | None = None,
) -> tuple[str, str, int]:
    """
    Initializes the RAM-disk scratchpad, computes segment duration, and resolves log destinations.

    Args:
        ram_disk (str): The directory path for the volatile RAM-disk scratchpad. Defaults to '/tmp/mkv_encode_ram'.
        output_dir (Path | str | None): The optional target output directory or log path. Defaults to None.
        start_time (int): The start time offset in seconds. Defaults to 0.
        end_time (int): The end time offset in seconds. Defaults to 0.
        my_preview_callable (Callable[[], str] | None): An optional callable used to dynamically resolve log paths. Defaults to None.

    Returns:
        tuple[str, str, int]: A tuple containing the preview output file path, the resolved log path, and the segment duration.
    """
    # VOLATILE DIRECTORY STAGING & INITIALIZATION
    # Checks if the RAM-disk directory exists; if missing, creates it recursively with existing path tolerance.
    if not os.path.exists(ram_disk):
        os.makedirs(ram_disk, exist_ok=True)

    # TEMPORAL BOUNDARY CALCULATION & FILE PATH RESOLUTION
    # Constructs the preview segment output file path and computes duration, ensuring a minimum bound of 1 second[cite: 8].
    output_file: str = os.path.join(ram_disk, "preview_segment.mkv")
    duration: int = max(1, end_time - start_time)

    # DYNAMIC LOG PATH RESOLUTION
    # Resolves the log path using the preview callable, an explicit output_dir, or falls back to the runtime-managed preview log path.
    if output_dir is None:
        resolved_log_path: str | None = (
            my_preview_callable() if my_preview_callable else preview_log_path
        )
        log_path: str = (
            str(resolved_log_path) if resolved_log_path is not None else ""
        )
    else:
        log_path = str(output_dir)

    # WORKSPACE MANIFEST RETURN
    # Returns the resolved preview output file path, log path, and computed duration[cite: 8].
    return output_file, log_path, duration
