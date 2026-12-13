from .constants import bins  # type: ignore[import-not-found]


# FFPEG SUBSYSTEM: BASE ARGUMENTS & FAST-SEEKING COMMAND BUILDER
# This utility assembles base FFmpeg binary commands, incorporating fast-seeking parameters,
# time duration limits, source file inputs, video stream mappings, and custom CLI flags.
# [>] EXECUTING BASE ARGUMENTS BUILDER
def build_base_args(
    source_path: str,
    start_time: int,
    duration: int,
    cli_flags: str,
) -> list[str]:
    """
    Assembles base FFmpeg binary arguments, fast-seeking, and stream mapping.

    Args:
        source_path (str): The filesystem path to the input media source file.
        start_time (int): The starting offset timestamp in seconds for fast-seeking.
        duration (int): The total duration in seconds to process from the source.
        cli_flags (str): Additional space-separated command-line flags to inject into the argument list.

    Returns:
        list[str]: A list of assembled command-line argument strings ready for subprocess execution.
    """
    # COMMAND ARRAY INITIALIZATION
    # Initializes the command list with the FFmpeg binary, banner suppression, log level,
    # input fast-seeking offset, source path, duration limit, and default libx265 video stream mapping.
    cmd: list[str] = [
        bins["FFMPEG"],
        "-hide_banner",
        "-loglevel",
        "info",
        "-ss",
        str(start_time),
        "-i",
        source_path,
        "-t",
        str(duration),
        "-map",
        "0:v:0",
        "-c:v",
        "libx265",
    ]

    # INJECTING PRIMARY CLI FLAGS
    # Splits and extends the command array with any additional user-defined CLI flags if provided.
    if cli_flags:
        cmd.extend(cli_flags.split())

    # COMMAND ARRAY RETURN
    # Returns the fully assembled list of command-line arguments.
    return cmd


# FFPEG SUBSYSTEM: OUTPUT ARGUMENTS & CONTAINER SPECIFICATIONS
# This utility appends output container specifications, metadata stripping parameters, overwrite flags,
# and target destination paths to the command-line argument list for Matroska multiplexing.
# [>] EXECUTING OUTPUT ARGUMENTS BUILDER
def build_output_args(cmd: list[str], output_file: str) -> list[str]:
    """
    Enforces Matroska container output specifications and metadata stripping.

    Args:
        cmd (list[str]): The existing list of command-line argument strings.
        output_file (str): The filesystem path to the target output media file.

    Returns:
        list[str]: The updated list of command-line argument strings including output specifications.
    """
    # APPENDING OUTPUT SPECIFICATIONS
    # Extends the command list with metadata stripping flags, Matroska container format enforcement, overwrite permission, and output file destination.
    cmd.extend(["-map_metadata", "-1", "-f", "matroska", "-y", output_file])

    # COMMAND ARRAY RETURN
    # Returns the modified command-line argument list.
    return cmd
