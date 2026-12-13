# VIDEO ENCODING COMMAND SUBSYSTEM: FFMPEG FEEDER COMMAND BUILDER
# This utility constructs FFmpeg feeder command lists for raw YUV4MPEG pipe streaming,
# configuring temporal boundaries, sample aspect ratio filters, and BT.709 color metadata tags.
# [>] EXECUTING FFMPEG FEEDER COMMAND BUILDER
def build_ffmpeg_feeder_cmd(
    ffmpeg_bin: str,
    source_path: str,
    start_time: int | float,
    duration: int | float,
    vf_chain: str | None = None,
) -> list[str]:
    """
    Constructs an FFmpeg feeder command list for raw YUV4MPEG pipe streaming with video filters and color metadata.

    Args:
        ffmpeg_bin (str): The file path or binary name of the FFmpeg executable.
        source_path (str): The file path of the input media source.
        start_time (int | float): The start time offset in seconds for seeking.
        duration (int | float): The duration of the segment in seconds.
        vf_chain (str | None): Optional video filter chain string. Defaults to None.

    Returns:
        list[str]: The fully constructed FFmpeg feeder command argument list.
    """
    # FFMPEG BASE COMMAND INITIALIZATION
    # Initializes the command list with binary configuration, logging flags, seek offsets, and duration parameters.
    ffmpeg_cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-loglevel",
        "info",
        "-ss",
        str(start_time),
        "-i",
        source_path,
        "-t",
        str(duration),
    ]

    # VIDEO FILTER CHAIN & SAMPLE ASPECT RATIO RESOLUTION
    # Appends or injects the sample aspect ratio setting into the video filter chain, or defaults to setsar=1/1.
    if vf_chain:
        if "setsar" not in vf_chain:
            vf_chain = f"{vf_chain},setsar=1/1"
        ffmpeg_cmd.extend(["-vf", vf_chain])
    else:
        ffmpeg_cmd.extend(["-vf", "setsar=1/1"])

    # METADATA STRIPPING & COLOR SPACE CONFIGURATION
    # Extends the command with metadata stripping flags, BT.709 color space tags, and YUV4MPEG pipe format parameters.
    ffmpeg_cmd.extend(
        [
            "-map_metadata",
            "-1",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-color_range",
            "tv",
            "-strict",
            "-1",
            "-f",
            "yuv4mpegpipe",
            "-pix_fmt",
            "yuv420p10le",
            "-",
        ]
    )

    # FFMPEG COMMAND RETURN
    # Returns the finalized FFmpeg feeder command list.
    return ffmpeg_cmd
