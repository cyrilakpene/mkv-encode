import sys
from typing import Any

from .constants import OutputInterceptor  # type: ignore[import-not-found]

# FFPEG SUBSYSTEM: FRAME PROGRESS INTERCEPTOR & REGEX PARSER
# This utility defines an output interceptor pattern matching regular expressions against FFmpeg execution streams
# to parse frame progress metrics, frame rates, file sizes, bitrates, execution speeds, and elapsed durations.
# [>] EXECUTING FRAME INTERCEPTOR INITIALIZATION
_FRAME_INTERCEPTOR = OutputInterceptor(
    # REGULAR EXPRESSION PATTERN
    # Compiled regex pattern capturing named groups for frame count, fps, file size, bitrate,
    # encoding speed, and elapsed time.
    pattern=(
        r"frame=\s*(?P<f_val>\d+).*?"
        r"fps=\s*(?P<fps_val>[\d.]+).*?"
        r"L?size=\s*(?P<size_val>[\d.]+[a-zA-Z]*).*?"
        r"bitrate=\s*(?P<br_val>[\d.kbits/s]+|N/A).*?"
        r"speed=\s*(?P<speed_val>[\d.xN/A\s]+).*?"
        r"elapsed=\s*(?P<e_val>[\d:]+)"
    ),
    # FORMATTING TEMPLATE STRING
    # Output template string mapping the captured regex named groups into a readable progress status message.
    template=(
        "{f_val} frames: {e_val} elapsed, {fps_val} fps "
        "({speed_val}), {br_val}, {size_val:<12}"
    ),
    # TARGET OUTPUT STREAM
    # The destination stream (sys.stdout) where formatted progress logs are emitted.
    stream=sys.stdout,
)


# VIDEO ENCODING COMMAND SUBSYSTEM: TELEMETRY PARSING & LIVE STREAM RENDERING
# This utility parses incoming encoder telemetry lines, filters progress indicators and keyframes,
# and renders formatted status updates to the terminal stream.
# [>] EXECUTING TELEMETRY PARSER & HANDLER
def parse_and_handle_telemetry(line: str) -> dict[str, Any]:
    """
    Parses and handles individual telemetry lines from encoder output, formatting and rendering progress to the terminal.

    Args:
        line (str): The raw text telemetry line to parse.

    Returns:
        dict[str, Any]: A dictionary of extracted regex match groups if a frame progress line was matched,
            otherwise an empty dictionary.
    """
    # LINE SANITIZATION & EMPTY CHECK
    # Strips whitespace from the input line and returns early if the line is empty.
    line = line.strip()
    if not line:
        return {}

    # FRAME PROGRESS INTERCEPTION & IN-PLACE RENDERING
    # Intercepts standard frame progress lines, strips terminal clear codes, updates the terminal in-place,
    # and returns the extracted regex match groups.
    if "frame=" in line:
        intercepted, groups = _FRAME_INTERCEPTOR.intercept_with_groups(line)
        clean_line = intercepted.removesuffix("\033[K")
        print(f"\r{clean_line}", end="", flush=True)
        return groups

    # KEYFRAME ANNOUNCEMENT HANDLING
    # Prints keyframe detection lines on a new line with standard formatting.
    elif "frame I:" in line:
        print(f"\n{line}")

    # ENCODER METRICS & INFO LOGGING
    # Prints critical encoder info lines, average QP, VMAF scores, and priority indicators.
    elif any(key in line for key in ["x265 [info]", "Avg QP", "VMAF", "priority:"]):
        print(f"{line}")

    # ENCODING COMPLETION LOGGING
    # Prints encoding completion or summary statistics lines.
    elif "encoded" in line:
        print(f"{line}")

    return {}
