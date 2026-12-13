# VIDEO ENCODING COMMAND SUBSYSTEM: FILTER CHAIN & METADATA APPLICATION
# This utility applies video filter chains or 10-bit color pixel format fallbacks,
# x265 encoder parameters, and standard BT.709 color metadata tags to FFmpeg command lists.
# [>] EXECUTING FILTER & METADATA APPLICATION
def apply_filters_and_metadata(
    cmd: list[str],
    vf_chain: str | None,
    x265_params: str,
) -> list[str]:
    """
    Applies video filter chains, 10-bit color depth fallbacks, and BT.709 metadata tags to an FFmpeg command.

    Args:
        cmd (list[str]): The base FFmpeg command argument list to extend.
        vf_chain (str | None): Optional video filter chain string.
        x265_params (str): Custom x265 encoder parameters string.

    Returns:
        list[str]: The extended FFmpeg command argument list.
    """
    # VIDEO FILTER CHAIN & PIXEL FORMAT RESOLUTION
    # Extends the command with the video filter chain if provided, or defaults to 10-bit YUV420p pixel format.
    if vf_chain:
        cmd.extend(["-vf", vf_chain])
    else:
        cmd.extend(["-pix_fmt", "yuv420p10le"])

    # ENCODER PARAMETERS & BT.709 COLOR METADATA INJECTION
    # Extends the command with x265 configuration parameters and BT.709 color space / range metadata flags.
    cmd.extend(
        [
            "-x265-params",
            x265_params,
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-color_range",
            "tv",
        ]
    )

    # EXTENDED COMMAND RETURN
    # Returns the fully updated and metadata-enriched FFmpeg command list.
    return cmd
