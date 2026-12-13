import os
import time
import shlex
from typing import Any

from .sanitizer import sanitize_and_flatten_profile  # type: ignore[import-not-found]
from .ffmpeg_feeder import build_ffmpeg_feeder_cmd  # type: ignore[import-not-found]
from .x265_args import build_x265_args  # type: ignore[import-not-found]
from .runner import run_pipe_session  # type: ignore[import-not-found]
from .constants import report_status, LogContext, log_path, telemetry_path, bins  # type: ignore[import-not-found]


# ENCODER SUBSYSTEM: DIRECT x265 BINARY HANDOFF & Y4M PIPE ORCHESTRATION
# This utility orchestrates direct y4m pipe encoding sessions by piping FFmpeg streams into x265 binaries,
# handling profile sanitization, workspace resolution, pipeline command construction, and error logging.
# [>] EXECUTING DIRECT x265 BINARY HANDOFF ORCHESTRATION
def execute_x265_binary_direct(
    context: dict[str, Any],
    source_path: str,
    vitals: dict[str, Any],
    raw_profile: dict[str, Any],
    start_time: int,
    vf_chain: str | None = None,
) -> dict[str, Any]:
    """
    Orchestrates a direct Y4M pipe encoding session from FFmpeg into x265.

    Args:
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        source_path (str): Filesystem path to the input media source file.
        vitals (dict[str, Any]): Stream vitals dictionary containing duration and stream metadata.
        raw_profile (dict[str, Any]): Raw encoding profile dictionary containing tunable parameters.
        start_time (int): Starting offset timestamp in seconds for the encoding segment.
        vf_chain (str | None): Optional video filter chain string for processing frames. Defaults to None.

    Returns:
        dict[str, Any]: A dictionary containing the encode log path and the generated HEVC output file path.
    """
    # DIRECT x265 HANDOFF INITIATION REPORT
    # Reports the initiation of the direct x265 binary handoff session via Y4M pipe.
    report_status(
        state="task",
        message="Initiating direct x265 binary handoff via Y4M pipe.",
        context=LogContext(
            component="core.shared.execute_x265_binary_direct",
            log_path=log_path,
            silent=True,
            trace_id="execute_x265_binary_direct",
            actor=context.get("user"),
            payload={
                "source_path": source_path,
                "start_time": start_time,
                "has_video_filter": vf_chain is not None,
            },
        ),
    )

    # PROFILE SANITIZATION & PARAMETER FLATTENING
    # Sanitizes and flattens the raw profile dictionary into valid x265 binary parameter mappings.
    x265_params_dict = sanitize_and_flatten_profile(raw_profile)

    # HARVEST COMPLETION TELEMETRY REPORT
    # Reports the number of extracted binary parameters harvested from the raw profile.
    report_status(
        state="info",
        message=f"Harvest complete: Extracted {len(x265_params_dict)} binary configuration keys.",
        context=LogContext(
            component="core.shared.execute_x265_binary_direct",
            log_path=log_path,
            silent=True,
            trace_id="execute_x265_binary_direct",
            actor=context.get("user"),
            payload={
                "parameter_keys": list(x265_params_dict.keys()),
            },
        ),
    )

    # SOURCE FILE EXISTENCE GUARD
    # Checks if the input source file exists on disk, reporting failure and returning early if missing.
    if not os.path.exists(source_path):
        report_status(
            state="fail",
            message=f"Source media path not found: {source_path!r}.",
            context=LogContext(
                component="core.shared.execute_x265_binary_direct",
                log_path=log_path,
                silent=False,
                trace_id="execute_x265_binary_direct",
                actor=context.get("user"),
                payload={
                    "error_type": "SourceFileNotFound",
                    "missing_source_path": source_path,
                },
            ),
        )
        return {}

    # TIMESTAMP & PATH CALCULATIONS
    # Computes session timestamps, log directories, source directory paths, output HEVC files, and segment durations.
    timestamp: int = int(time.time())
    source_dir: str = os.path.dirname(source_path)
    output_file: str = os.path.join(source_dir, f"encode_{timestamp}.hevc")
    end_time: int = vitals.get("duration", 0)
    duration: int = max(1, end_time - start_time)

    # SESSION INITIALIZATION REPORT
    # Reports the initialized segment duration and target HEVC stream configuration.
    report_status(
        state="info",
        message=f"Session initialized: Segment duration {duration}s | Targeting HEVC output.",
        context=LogContext(
            component="core.shared.execute_x265_binary_direct",
            log_path=log_path,
            silent=True,
            trace_id="execute_x265_binary_direct",
            actor=context.get("user"),
            payload={
                "segment_duration_seconds": duration,
                "output_file": output_file,
                "timestamp": timestamp,
            },
        ),
    )

    # COMMAND BUILDING: FFMPEG FEEDER & x265 ARGUMENTS
    # Constructs the FFmpeg Y4M feeder command and the x265 encoder argument list.
    ffmpeg_cmd = build_ffmpeg_feeder_cmd(
        bins["FFMPEG"], source_path, start_time, duration, vf_chain
    )
    x265_cmd = build_x265_args(bins["X265"], x265_params_dict, vitals, output_file)

    # FULL PIPE COMMAND ASSEMBLY
    # Joins the FFmpeg and x265 command arrays into a unified shell pipe command with stderr redirection.
    full_pipe_cmd: str = f"({shlex.join(ffmpeg_cmd)} | {shlex.join(x265_cmd)}) 2>&1"

    # ARCHIVE PIPE LATCHING REPORT
    # Reports the initiation of downstream bitstream writing to the target output file.
    report_status(
        state="info",
        message=f"Latching archive pipe: Initiating downstream bitstream write to {os.path.basename(output_file)!r}.",
        context=LogContext(
            component="core.shared.execute_x265_binary_direct",
            log_path=log_path,
            silent=True,
            trace_id="execute_x265_binary_direct",
            actor=context.get("user"),
            payload={
                "output_file": output_file,
                "ffmpeg_command_length": len(ffmpeg_cmd),
                "x265_command_length": len(x265_cmd),
                "command_pipeline": full_pipe_cmd,
            },
        ),
    )

    # PIPE SESSION EXECUTION & ERROR HANDLING
    # Executes the piped subprocess session, evaluating return codes and handling critical exceptions.
    try:
        returncode = run_pipe_session(context, full_pipe_cmd)

        if returncode != 0:
            report_status(
                state="fail",
                message=f"Encoding engine crashed: Session terminated with exit code {returncode}.",
                context=LogContext(
                    component="core.shared.execute_x265_binary_direct",
                    log_path=log_path,
                    silent=False,
                    trace_id="execute_x265_binary_direct",
                    actor=context.get("user"),
                    payload={
                        "error_type": "PipelineExecutionFailed",
                        "returncode": returncode,
                        "output_file": output_file,
                    },
                ),
            )
        else:
            report_status(
                state="done",
                message=f"Encoding stabilized: Bitstream successfully written to {output_file!r}.",
                context=LogContext(
                    component="core.shared.execute_x265_binary_direct",
                    log_path=log_path,
                    silent=False,
                    trace_id="execute_x265_binary_direct",
                    actor=context.get("user"),
                    payload={
                        "returncode": returncode,
                        "output_file": output_file,
                    },
                ),
            )

    except Exception as e:
        report_status(
            state="fail",
            message=f"Orchestrator execution fault encountered: {str(e)}.",
            context=LogContext(
                component="core.shared.execute_x265_binary_direct",
                log_path=log_path,
                silent=False,
                trace_id="execute_x265_binary_direct",
                actor=context.get("user"),
                exception=str(e),
                payload={
                    "error_type": type(e).__name__,
                    "exception_message": str(e),
                    "output_file": output_file,
                },
            ),
        )

    # ENCODE MANIFEST RETURN
    # Returns a dictionary containing the encode log path and target output file path.
    return {"encode_log": telemetry_path, "encode_path": output_file}
