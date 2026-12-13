from typing import Any

from .constants import bins  # type: ignore[import-not-found]


# AUDIO SUBSYSTEM: AUDIO EXTRACTION & OPUS TRANSCODING COMMAND BUILDER
# This utility assembles FFmpeg command vectors for physical bitstream audio extraction
# or Opus transcoding, handling stream mapping, audio filter chains, bitrate options, and output destinations.
# [>] EXECUTING AUDIO EXTRACTION COMMAND BUILDER
def build_audio_extraction_cmd(
    source_path: str,
    idx: int,
    task: dict[str, Any],
    output_path: str,
) -> list[str]:
    """
    Assembles the FFmpeg vector for physical bitstream extraction or Opus transcoding.

    Args:
        source_path (str): Filesystem path to the input media source file.
        idx (int): Stream index for the target audio track.
        task (dict[str, Any]): Task configuration dictionary specifying transcode requirements.
        output_path (str): Filesystem path to the destination output audio file.

    Returns:
        list[str]: A list of assembled command-line argument strings ready for subprocess execution.
    """
    # COMMAND ARRAY INITIALIZATION
    # Initializes the command list with the FFmpeg binary, banner suppression, error log level,
    # zero start offset, source file input, and audio stream mapping index.
    cmd: list[str] = [
        bins["FFMPEG"],
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        "0",
        "-i",
        source_path,
        "-map",
        f"0:{idx}",
    ]

    # TRANSCODE VS COPY STREAM RESOLUTION
    # Appends Opus transcoding parameters with stereo channel downmixing or bitstream copy flags based on task specifications.
    if task.get("transcode"):
        cmd.extend(
            [
                "-c:a",
                "libopus",
                "-b:a",
                "256k",
                "-vbr",
                "on",
                "-af",
                "aformat=channel_layouts=stereo",
            ]
        )
    else:
        cmd.extend(["-c:a", "copy"])

    # OUTPUT SPECIFICATIONS & COMMAND RETURN
    # Appends overwrite confirmation and output file path before returning the completed argument list.
    cmd.extend(["-y", output_path])
    return cmd
