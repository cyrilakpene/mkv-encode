import os
from pathlib import Path
from typing import Any, Callable

from .workspace import prepare_workspace  # type: ignore[import-not-found]
from .args import build_base_args, build_output_args  # type: ignore[import-not-found]
from .filters import apply_filters_and_metadata  # type: ignore[import-not-found]
from .runner import run_session  # type: ignore[import-not-found]
from .constants import report_status, LogContext, log_path  # type: ignore[import-not-found]


# FFMPEG SUBSYSTEM: VOLATILE PREVIEW SEGMENT ORCHESTRATION & RAM-DISK ENCODING
# This utility orchestrates transient video preview encoding tasks within a RAM-disk environment,
# preparing workspaces, assembling FFmpeg command chains, running subprocess sessions, and handling telemetry reporting.
# [>] EXECUTING PREVIEW SEGMENT ORCHESTRATION
def execute_preview_segment(
    context: dict[str, Any],
    source_path: str,
    cli_flags: str,
    x265_params: str,
    start_time: int,
    end_time: int,
    vf_chain: str | None = None,
    ram_disk: str = "/tmp/mkv_encode_ram",
    output_dir: Path | str | None = None,
    *,
    my_preview_callable: Callable[[], str] | None = None,
) -> dict[str, Any]:
    """
    Orchestrates a transient encoding task within a RAM-disk environment.

    Args:
        context (dict[str, Any]): Execution context object for session management. Defaults to None.
        source_path (str): The filesystem path to the input media source file.
        cli_flags (str): Additional command-line flags to inject into the FFmpeg command.
        x265_params (str): Encoder-specific parameters for libx265 encoding.
        start_time (int): The starting timestamp offset in seconds for the preview segment.
        end_time (int): The ending timestamp in seconds for the preview segment.
        vf_chain (str | None): Optional video filter chain string for processing frames. Defaults to None.
        ram_disk (str): Filesystem path to the RAM-disk directory for volatile outputs. Defaults to "/tmp/mkv_encode_ram".
        output_dir (Path | str | None): Optional permanent output directory destination. Defaults to None.
        my_preview_callable (Callable[[], str] | None): Optional custom preview callback function. Defaults to None.

    Returns:
        dict[str, Any]: A dictionary containing telemetry paths, including preview log paths and output file paths.
    """
    # VOLATILE PREVIEW SESSION INITIATION REPORT
    # Reports the initiation of the volatile preview session within the specified RAM-disk path.
    report_status(
        state="task",
        message=f"Initiating volatile preview session at RAM-disk path: {ram_disk!r}.",
        context=LogContext(
            component="core.shared.execute_preview_segment",
            log_path=log_path,
            silent=True,
            trace_id="execute_preview_segment",
            actor=context.get("user"),
            payload={
                "ram_disk": ram_disk,
                "source_path": source_path,
                "start_time": start_time,
                "end_time": end_time,
            },
        ),
    )

    # WORKSPACE PREPARATION & DURATION CALCULATION
    # Prepares the RAM-disk workspace, resolves output destinations, and computes preview duration.
    output_file, preview_log_path, duration = prepare_workspace(
        ram_disk=ram_disk,
        output_dir=output_dir,
        start_time=start_time,
        end_time=end_time,
        my_preview_callable=my_preview_callable,
    )

    # WORKSPACE PREPARATION & DURATION CALCULATION
    # Prepares the RAM-disk workspace, resolves output destinations, and computes preview duration.
    output_file, preview_log_path, duration = prepare_workspace(
        ram_disk=ram_disk,
        output_dir=output_dir,
        start_time=start_time,
        end_time=end_time,
        my_preview_callable=my_preview_callable,
    )

    # LOG FILE TRUNCATION & RESET
    # Truncates the session log file at the start of each trial so it always starts with a blank slate.
    if preview_log_path and os.path.exists(preview_log_path):
        with open(preview_log_path, "w"):
            pass

    # PREVIEW PARAMETERS TELEMETRY REPORT
    # Reports preview duration and log file metadata silently to the log path.
    report_status(
        state="item",
        message=f"Preview parameters configured: Duration {duration}s | Log path: {os.path.basename(preview_log_path)!r}.",
        context=LogContext(
            component="core.shared.execute_preview_segment",
            log_path=log_path,
            silent=True,
            trace_id="execute_preview_segment",
            actor=context.get("user"),
            payload={
                "preview_duration_seconds": duration,
                "preview_log_path": preview_log_path,
                "output_file": output_file,
            },
        ),
    )

    # COMMAND BUILDING: BASE ARGUMENTS
    # Assembles the base FFmpeg argument list with input sources, start offsets, and durations.
    cmd = build_base_args(
        source_path=source_path,
        start_time=start_time,
        duration=duration,
        cli_flags=cli_flags,
    )

    # COMMAND BUILDING: FILTERS & ENCODER PARAMETERS
    # Applies video filter chains and x265 encoder parameters to the command list.
    cmd = apply_filters_and_metadata(
        cmd=cmd,
        vf_chain=vf_chain,
        x265_params=x265_params,
    )

    # COMMAND BUILDING: OUTPUT SPECIFICATIONS
    # Appends container output parameters, metadata stripping, and target output file destinations.
    cmd = build_output_args(cmd, output_file)

    # FFMPEG COMMAND CONSTRUCTION READY REPORT
    # Reports that the FFmpeg command has been fully constructed and is ready for volatile execution.
    report_status(
        state="info",
        message="FFmpeg preview command construction complete: Ready for volatile execution.",
        context=LogContext(
            component="core.shared.execute_preview_segment",
            log_path=log_path,
            silent=True,
            trace_id="execute_preview_segment",
            actor=context.get("user"),
            payload={
                "command_length": len(cmd),
                "has_video_filter": vf_chain is not None,
                "x265_params_configured": bool(x265_params),
            },
        ),
    )

    # SUBPROCESS EXECUTION & EXCEPTION HANDLING
    # Executes the FFmpeg session, catching and logging critical failures if the RAM encode fails.
    try:
        run_session(
            context=context,
            cmd=cmd,
        )
    except Exception as e:
        report_status(
            state="fail",
            message=f"Session critical fault: RAM-disk preview encode failed -> {e}",
            context=LogContext(
                component="core.shared.execute_preview_segment",
                log_path=log_path,
                silent=False,
                trace_id="execute_preview_segment",
                actor=context.get("user"),
                exception=str(e),
                payload={
                    "error_type": type(e).__name__,
                    "exception_message": str(e),
                    "preview_log_path": preview_log_path,
                },
            ),
        )
        return {"log_path": preview_log_path, "output_dir": output_dir}

    # PREVIEW READINESS SUCCESS REPORT
    # Reports successful completion and readiness of the RAM-resident preview output file.
    report_status(
        state="done",
        message=f"Preview encoding stabilized and ready in RAM: {output_file!r}.",
        context=LogContext(
            component="core.shared.execute_preview_segment",
            log_path=log_path,
            silent=True,
            trace_id="execute_preview_segment",
            actor=context.get("user"),
            payload={
                "preview_path": output_file,
                "preview_log_path": preview_log_path,
                "file_exists": os.path.exists(output_file),
            },
        ),
    )

    # PREVIEW MANIFEST RETURN
    # Returns a dictionary containing the preview log path and generated preview file path.
    return {"log_path": preview_log_path, "preview_path": output_file}
