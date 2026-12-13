from typing import Set

from .enums import ProbeScope  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: FFPROBE COMMAND BUILDER
# This utility constructs targeted FFprobe argument lists and stream selectors
# based on active probe scope targets and media analysis parameters.
# [>] EXECUTING FFPROBE COMMAND CONSTRUCTION
def build_ffprobe_command(
    file_path: str, bins: dict[str, str], target_scopes: Set[ProbeScope]
) -> list[str]:
    """
    Constructs the targeted FFprobe argument list based on active scope targets.

    Args:
        file_path (str): The filesystem path to the target media file to probe.
        bins (str, str): Contains the binary path for FFPROBE.
        target_scopes (Set[ProbeScope]): A set of active probe scope targets (e.g., ALL, FAST, VIDEO, AUDIO, SUBTITLE).

    Returns:
        list[str]: A list of command-line argument strings ready for execution with FFprobe.
    """
    # STREAM SELECTOR & DISPLAY FLAGS INITIALIZATION
    # Initializes stream selection arguments and default stream/format display flags.
    stream_selector: list[str] = []
    display_flags: list[str] = ["-show_format", "-show_streams"]

    # SCOPE EVALUATION: FAST
    # Configures lightweight format-only output when FAST is the sole scope to avoid unnecessary stream probing.
    if target_scopes == {ProbeScope.FAST}:
        display_flags = ["-show_entries", "format"]
    elif ProbeScope.ALL not in target_scopes:
        # GRANULAR SCOPE EVALUATION: STREAM SELECTION
        # Collects individual media stream types (video, audio, subtitle) based on active scopes.
        selectors: list[str] = []
        if ProbeScope.VIDEO in target_scopes:
            selectors.append("v")
        if ProbeScope.AUDIO in target_scopes:
            selectors.append("a")
        if ProbeScope.SUBTITLE in target_scopes:
            selectors.append("s")

        # STREAM SELECTOR ASSEMBLY
        # Assembles the FFprobe flags for stream selection and stream/format data display if selectors exist.
        if selectors:
            stream_selector = [
                "-select_streams",
                ",".join(selectors),
            ]
            display_flags = ["-show_streams", "-show_format"]

    # COMMAND-LINE ARGUMENT LIST ASSEMBLY
    # Combines the base FFprobe executable, error logging controls, analysis limits, JSON format,
    # dynamic stream selectors, display flags, and the target file path into the final command argument list.
    FFPROBE = bins["FFPROBE"]
    return [
        FFPROBE,
        "-v",
        "error",
        "-analyzeduration",
        "100M",
        "-probesize",
        "100M",
        "-print_format",
        "json",
        *display_flags,
        *stream_selector,
        file_path,
    ]
