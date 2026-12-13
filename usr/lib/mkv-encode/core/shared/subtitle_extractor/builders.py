from .constants import bins  # type: ignore[import-not-found]


# SUBTITLE PROCESSING SUBSYSTEM: SUBTITLE EXTRACTION COMMAND BUILDER
# This utility assembles FFmpeg command vectors for focused subtitle bitstream extraction
# using zero-loss copy mode and mapped index selectors.
# [>] EXECUTING SUBTITLE EXTRACTION COMMAND BUILDER
def build_subtitle_extraction_cmd(
    source_path: str,
    idx: int,
    output_path: str,
) -> list[str]:
    """
    Assembles the FFmpeg vector for focused subtitle bitstream extraction using zero-loss copy.

    Args:
        source_path (str): The file path of the input media source container.
        idx (int): The stream index of the subtitle track to extract.
        output_path (str): The target file path for the extracted subtitle asset.

    Returns:
        list[str]: The constructed FFmpeg command argument list for subtitle extraction.
    """
    # FFMPEG SUBTITLE EXTRACTION COMMAND ASSEMBLY
    # Constructs the FFmpeg command list configuring binary execution, error logging levels, input paths, stream mapping, and zero-loss copying.
    return [
        bins["FFMPEG"],
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        source_path,
        "-map",
        f"0:{idx}",
        "-c",
        "copy",
        "-y",
        output_path,
    ]
