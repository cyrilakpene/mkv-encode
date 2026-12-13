import sys
from typing import Any

from .constants import OutputInterceptor  # type: ignore[import-not-found]

# VIDEO ENCODING COMMAND SUBSYSTEM: FRAME PROGRESS INTERCEPTOR DEFINITION
# This component defines the global frame progress output interceptor instance,
# configuring regular expression pattern matching and formatting templates for live x265 telemetry.
# [>] INITIALIZING FRAME INTERCEPTOR INSTANCE
_FRAME_INTERCEPTOR = OutputInterceptor(
    # REGULAR EXPRESSION PATTERN MATCHING
    # Compiled regex pattern configured with named capture groups to extract x265 frame counts,
    # processing frame rates, and compressed bitrates directly from x265 output lines.
    pattern=(
        r"(?P<f_val>\d+)\s+frames:\s*"
        r"(?P<fps_val>[\d.]+)\s+fps,\s*"
        r"(?P<br_val>[\d.]+\s*kb/s)"
    ),
    # FORMATTING TEMPLATE STRING
    # Output template formatting the captured named groups into a readable, aligned telemetry status message.
    template=("{f_val} frames encoded: {fps_val} fps, bitrate: {br_val:<12}"),
    # TARGET OUTPUT STREAM
    # Specifies the target destination stream (sys.stdout) for emitted progress logs.
    stream=sys.stdout,
)


# VIDEO ENCODING COMMAND SUBSYSTEM: TELEMETRY PARSING & REPORTING
# This utility parses incoming encoder telemetry lines, intercepts frame progress with fallback checks,
# and renders formatted status updates and encoder metrics to the terminal stream.
# [>] EXECUTING TELEMETRY PARSER & REPORTER
def parse_and_report_telemetry(line: str) -> dict[str, Any]:
    """
    Parses and reports individual telemetry lines from encoder output, formatting and rendering progress to the terminal.

    Args:
        line (str): The raw text telemetry line to parse and report.

    Returns:
        dict[str, Any]: A dictionary of extracted regex match groups if a frame progress line was matched, otherwise an empty dictionary.
    """
    # FRAME PROGRESS INTERCEPTION & FALLBACK CHECK
    # Intercepts x265 progress lines containing frame counts, strips terminal clear codes,
    # falls back to line stripping if unmatched, and extracts named regex match groups.
    if "frames:" in line:
        intercepted, groups = _FRAME_INTERCEPTOR.intercept_with_groups(line)
        clean_line = intercepted.removesuffix("\033[K")

        if intercepted == line:
            clean_line = line.strip()

        print(f"\r{clean_line}", end="", flush=True)
        return groups

    # KEYFRAME ANNOUNCEMENT HANDLING
    # Prints keyframe detection lines on a new line with standard formatting.
    elif "frame I:" in line:
        print(f"\n{line}")

    # ENCODER METRICS & INFO LOGGING
    # Prints stripped encoder info lines, average QP, VMAF scores, and priority indicators.
    elif any(key in line for key in ["x265 [info]", "Avg QP", "VMAF", "priority:"]):
        print(f"{line.strip()}")

    # ENCODING COMPLETION LOGGING
    # Prints encoding completion or summary statistics lines.
    elif "encoded" in line:
        print(f"{line}")

    return {}
