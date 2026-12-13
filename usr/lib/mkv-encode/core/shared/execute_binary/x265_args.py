from typing import Any, Iterable, cast

from .constants import VALUELESS_FLAGS, STRICT_BOOLEANS  # type: ignore[import-not-found]


# ENCODER SUBSYSTEM: x265 PARAMETER MAPPING & CLI COMMAND BUILDER
# This utility builds x265 encoder command-line arguments by parsing dictionary parameters,
# handling valueless and boolean flags, applying Dolby Vision and HDR color presets, and setting output profile options.
# [>] EXECUTING x265 ARGUMENTS BUILDER
def build_x265_args(
    x265_bin: str,
    x265_params_dict: dict[str, Any],
    vitals: dict[str, Any],
    output_file: str,
) -> list[str]:
    """
    Constructs x265 command-line argument lists from parameter dictionaries and stream vitals.

    Args:
        x265_bin (str): The filesystem path or command name for the x265 encoder binary executable.
        x265_params_dict (dict[str, Any]): Dictionary of encoder parameter keys and values.
        vitals (dict[str, Any]): Stream vitals dictionary containing HDR and Dolby Vision metadata.
        output_file (str): Filesystem path to the destination output media file.

    Returns:
        list[str]: A list of fully assembled x265 command-line arguments ready for process execution.
    """
    # BASE x265 COMMAND INITIALIZATION
    # Initializes the x265 command list with the binary and raw y4m input stream flag.
    x265_cmd = [x265_bin, "--y4m"]

    # PARAMETER DICTIONARY ITERATION & PARSING
    # Iterates over each parameter key-value pair, filtering empty values and formatting cli flags.
    for key, val in x265_params_dict.items():
        if val is None or val == "":
            continue

        cli_key = key.replace("_", "-")

        # VALUELESS FLAG RESOLUTION
        # Handles flags that do not require explicit values, including special handling for scenecut toggles.
        if cli_key in VALUELESS_FLAGS:
            if val is True or str(val).lower() in ["true", "1", "on"]:
                x265_cmd.append(f"--{cli_key}")
            elif cli_key == "hist-scenecut":
                x265_cmd.append("--no-hist-scenecut")
            continue

        # NUMERIC & ENCODER-SPECIFIC TUNEABLE FORMATTING
        # Formats high-precision encoder flags such as crf, aq-strength, psy-rd, and ctu.
        if cli_key in [
            "crf",
            "aq-strength",
            "qcomp",
            "psy-rd",
            "psy-rdoq",
            "merange",
            "rskip",
            "ctu",
        ]:
            x265_cmd.append(f"--{cli_key}")
            x265_cmd.append(str(val).replace(":", ","))
            continue

        # STRICT BOOLEAN FLAG FORMATTING
        # Evaluates boolean states and applies standard or inverted boolean flag prefixes (e.g., no-).
        if cli_key in STRICT_BOOLEANS or isinstance(val, bool):
            is_on: bool = str(val).lower() in ["true", "1", "on"]
            prefix: str = "" if is_on else "no-"
            x265_cmd.append(f"--{prefix}{cli_key}")
            continue

        # GENERAL PARAMETER APPENDING
        # Appends standard parameters, converting lists and tuples to comma-separated strings.
        x265_cmd.append(f"--{cli_key}")
        if isinstance(val, (list, tuple)):
            x265_cmd.append(",".join(str(item) for item in cast(Iterable[Any], val)))
        else:
            x265_cmd.append(str(val).replace(":", ",").strip())

    # STREAM VITALS EXTRACTION: DOLBY VISION & HDR DETECTION
    # Extracts Dolby Vision profile and high dynamic range status flags from stream vitals.
    dovi_profile = vitals.get("dovi_profile", False)
    is_hdr = vitals.get("is_hdr", False)

    # COLOR SUBSYSTEM PRESET INJECTION
    # Extends command arguments with BT.709 color primaries or video signal type presets based on HDR status.
    if dovi_profile or is_hdr:
        x265_cmd.extend(
            [
                "--colorprim",
                "bt709",
                "--transfer",
                "bt709",
                "--colormatrix",
                "bt709",
                "--range",
                "limited",
            ]
        )
    else:
        x265_cmd.extend(["--video-signal-type-preset", "BT709_YCC"])

    # OUTPUT DEPTH & PROFILE CONFIGURATION
    # Appends 10-bit output depth, main10 profile, stdin input, and output destination arguments.
    x265_cmd.extend(["--output-depth", "10", "--profile", "main10"])
    x265_cmd.extend(["--input", "-", "--output", str(output_file)])

    # x265 COMMAND MANIFEST RETURN
    # Returns the fully assembled list of x265 command-line arguments.
    return x265_cmd
