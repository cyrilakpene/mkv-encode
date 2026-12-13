import time
from typing import Any

from .telemetry import parse_and_report_telemetry  # type: ignore[import-not-found]
from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    telemetry_path,  # type: ignore[import-not-found]
    open_secure_session,  # type: ignore[import-not-found]
    interactive_monitor,  # type: ignore[import-not-found]
)


# VIDEO ENCODING COMMAND SUBSYSTEM: PIPE SESSION EXECUTION & TELEMETRY LOGGING
# This utility executes full pipeline shell commands through secure sessions, streams and logs output to disk,
# monitors telemetry in real-time, and returns the final process return code.
# [>] EXECUTING PIPE SESSION RUNNER
def run_pipe_session(context: Any, full_pipe_cmd: str) -> int:
    """
    Executes a full pipeline shell command through a secure session, logging output to disk and reporting telemetry.

    Args:
        context (Any): The execution context or configuration object required by the secure session.
        full_pipe_cmd (str): The complete shell pipeline command string to execute.

    Returns:
        int: The final process return code from the session handle.
    """
    # SHELL COMMAND ASSEMBLY
    # Assembles the final shell command list targeting the Bourne shell with the provided pipeline string.
    final_call: list[str] = ["/bin/sh", "-c", full_pipe_cmd]

    # LOG PATH VALIDATION CHECK
    # Verifies that a valid log path destination is configured before starting session execution.
    if telemetry_path is None:
        raise RuntimeError(
            "A log path must be configured before running a pipe session."
        )

    # SECURE SESSION & INTERACTIVE MONITOR EXECUTION
    # Opens a secure session and wraps it with the interactive monitor context manager for pause/resume handling.
    with open_secure_session(ctx=context, cmd=final_call) as session:
        with interactive_monitor(
            session=session,
            pause_msg="[Encoder Paused]",
            resume_msg="[Encoder Resumed]",
        ) as monitor:
            with open(telemetry_path, "w") as f_log:
                # PROCESS MONITORING & LOG STREAMING LOOP
                # Continuously reads output lines from the session until the process terminates and buffers are flushed.
                while True:
                    # NON-BLOCKING KEYSTROKE POLL
                    # Polls standard input for live pause or resume keystrokes via the interactive monitor.
                    monitor.poll()

                    lines = session.read_all()
                    for line in lines:
                        line_str = line.strip()
                        if not line_str:
                            continue

                        # LOG WRITING & TELEMETRY REPORTING
                        # Writes the raw telemetry line to the log file, flushes buffers, and reports telemetry.
                        f_log.write(line)
                        f_log.flush()
                        groups = parse_and_report_telemetry(line_str)

                        # STATUS BROADCAST & TELEMETRY REPORTING
                        # Emits ffmpeg process telemetry to the resolved session log destination, including extracted metrics.
                        report_status(
                            state=None,
                            message=line_str,
                            context=LogContext(
                                component="core.shared.execute_preview_segment",
                                log_format="legacy",
                                log_path=telemetry_path,
                                include_timestamp=False,
                                suppressed=True,
                            ),
                        )

                        # EXTRACTED METRICS & PAYLOAD PARSING
                        # Populates extracted regex group metrics (frame count, fps, bitrate) if available.
                        payload_groups = groups if groups else {}

                        # STATUS BROADCAST & TELEMETRY REPORTING
                        # Emits silent periodic process telemetry to the resolved session log destination.
                        report_status(
                            state="proc",
                            message="Encoding the pipeline stream.",
                            context=LogContext(
                                component="core.shared.run_pipe_session",
                                log_path=log_path,
                                silent=True,
                                is_loop=600.0,
                                trace_id="run_pipe_session",
                                actor=context.get("user"),
                                payload={
                                    "command_length": len(final_call),
                                    "target_log_path": log_path,
                                    "process_alive": session.is_alive(),
                                    "is_paused": monitor.is_paused,
                                    **payload_groups,
                                },
                            ),
                        )

                    # PROCESS TERMINATION CHECK
                    # Breaks the monitoring loop when the underlying session process is no longer alive and all lines are consumed.
                    if not session.is_alive() and not lines:
                        break

                    # POLLING INTERVAL SLEEP
                    # Sleeps briefly between polling cycles to prevent excessive CPU utilization.
                    time.sleep(0.1)

    # PROCESS RETURN CODE EXTRACTION & RETURN
    return session.proc.returncode
