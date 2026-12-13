import time
from typing import Any

from .telemetry import parse_and_handle_telemetry  # type: ignore[import-not-found]
from .constants import open_secure_session  # type: ignore[import-not-found]
from .constants import report_status, LogContext, preview_log_path, log_path  # type: ignore[import-not-found]


# VIDEO ENCODING COMMAND SUBSYSTEM: SECURE SESSION EXECUTION & TELEMETRY MONITORING
# This utility executes encoding commands through secure session wrappers, streams output logs to disk,
# and monitors active process execution with periodic reporting and telemetry parsing.
# [>] EXECUTING SESSION RUNNER
def run_session(
    context: Any,
    cmd: list[str],
) -> None:
    """
    Executes the command through a secure session wrapper, streaming logs to disk
    and monitoring process execution using the logging and reporting libraries.

    Args:
        context (Any): The execution context or configuration object required by the secure session.
        cmd (list[str]): The fully constructed command argument list to execute.

    Returns:
        None
    """
    # TARGET LOG PATH RESOLUTION
    # Resolves the log destination, falling back to the runtime-managed preview log path if none is provided.
    target_log_path = preview_log_path

    # SECURE SESSION INITIALIZATION & EXECUTION CONTEXT
    # Opens a secure session context manager using the provided execution context and command list.
    with open_secure_session(ctx=context, cmd=cmd) as session:
        # PROCESS MONITORING & LOG STREAMING LOOP
        # Continuously reads output lines from the session until the process terminates and buffers are flushed.
        while True:
            lines = session.read_all()
            for line in lines:
                line_str = line.strip()
                if not line_str:
                    continue

                # TELEMETRY PARSING & EVENT HANDLING
                # Parses and handles individual telemetry lines from the active stream and captures regex groups.
                groups = parse_and_handle_telemetry(line_str)

                # STATUS BROADCAST & TELEMETRY REPORTING
                # Emits ffmpeg process telemetry to the resolved session log destination, including extracted metrics.
                report_status(
                    state=None,
                    message=line_str,
                    context=LogContext(
                        component="core.shared.execute_preview_segment",
                        log_format="legacy",
                        log_path=target_log_path,
                        include_timestamp=False,
                        suppressed=True,
                    ),
                )

                # EXTRACTED METRICS & ELAPSED TIME PARSING
                # Extracts elapsed time string directly for elapsed_ms.
                e_val = groups.get("e_val")
                elapsed_ms = e_val

                # PAYLOAD CLEANUP (EXCLUDE E_VAL FROM PAYLOAD)
                # Filters out e_val from the captured groups dictionary for the payload.
                payload_groups = (
                    {k: v for k, v in groups.items() if k != "e_val"} if groups else {}
                )

                # STATUS BROADCAST & TELEMETRY REPORTING
                # Emits silent periodic process telemetry to the resolved session log destination.
                report_status(
                    state="proc",
                    message="Encoding the preview video.",
                    context=LogContext(
                        component="core.shared.execute_preview_segment",
                        log_path=log_path,
                        silent=True,
                        is_loop=60.0,
                        trace_id="execute_preview_segment",
                        actor=context.get("user"),
                        elapsed_ms=elapsed_ms,
                        payload={
                            "command_length": len(cmd),
                            "target_log_path": target_log_path,
                            "process_alive": session.is_alive(),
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
