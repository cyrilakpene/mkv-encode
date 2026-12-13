import os
from typing import Any

from .builders import build_subtitle_extraction_cmd  # type: ignore[import-not-found]
from .runner import execute_subtitle_task  # type: ignore[import-not-found]
from .telemetry import compile_asset_record  # type: ignore[import-not-found]
from .constants import report_status, LogContext, log_path  # type: ignore[import-not-found]


# SUBTITLE SUBSYSTEM: SUBTITLE HARVEST & SECURE EXTRACTION ORCHESTRATION
# This utility orchestrates the focused harvest of subtitle assets using secure command execution,
# filtering subtitle tasks, executing extraction tasks, validating output files, and compiling asset records.
# [>] EXECUTING SUBTITLE HARVEST SUITE
def execute_subtitle_extraction(
    context: dict[str, Any], source_path: str, tasks: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Focused harvest engine for subtitle assets using run_secure_cmd.
    Excludes attachment extraction to bypass sandbox Exit 234 conflicts.

    Args:
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        source_path (str): Filesystem path to the input media source file.
        tasks (list[dict[str, Any]]): List of task dictionaries specifying indices, stream types, and output configurations.

    Returns:
        list[dict[str, Any]]: A list of compiled asset record dictionaries for successfully extracted subtitle streams.
    """
    # SOURCE DIRECTORY RESOLUTION & TASK FILTERING
    # Resolves the absolute source directory and filters the task list to isolate subtitle-specific operations.
    source_dir = os.path.abspath(os.path.dirname(source_path))
    generated_files: list[dict[str, Any]] = []

    sub_tasks = [t for t in tasks if t.get("type") == "subtitle"]

    # SUBTITLE TASK EXISTENCE GUARD
    # Reports a warning and returns early if no subtitle tasks are present in the blueprint.
    if not sub_tasks:
        report_status(
            state="warn",
            message="No subtitle tasks detected in pipeline blueprint. Skipping extraction harvest.",
            context=LogContext(
                component="core.shared.execute_subtitle_extraction",
                log_path=log_path,
                silent=False,
                trace_id="execute_subtitle_extraction",
                actor=context.get("user"),
                payload={"tasks_detected": 0},
            ),
        )
        return []

    # SUBTITLE HARVEST INITIATION REPORT
    # Reports the start of the subtitle harvest batch process for the targeted count.
    report_status(
        state="task",
        message=f"Initiating subtitle harvest sequence: {len(sub_tasks)} targets queued.",
        context=LogContext(
            component="core.shared.execute_subtitle_extraction",
            log_path=log_path,
            silent=True,
            trace_id="execute_subtitle_extraction",
            actor=context.get("user"),
            payload={"target_count": sub_tasks},
        ),
    )

    # TASK ITERATION & EXTRACTION LOOP
    # Iterates over each subtitle task, constructing extraction commands and processing execution results.
    for task in sub_tasks:
        idx = task["index"]
        filename = task["output_name"]
        output_path = os.path.join(source_dir, filename)

        cmd = build_subtitle_extraction_cmd(source_path, idx, output_path)

        # SUBPROCESS EXECUTION & ASSET VALIDATION
        # Executes the subtitle task command, verifying return codes, file non-zero sizes, and disk existence.
        try:
            result = execute_subtitle_task(context, cmd)

            if result and result.returncode == 0 and os.path.getsize(output_path) > 0:
                if os.path.exists(output_path):
                    asset_record = compile_asset_record(output_path, idx, task)
                    generated_files.append(asset_record)

                    report_status(
                        state="item",
                        message=f"Stabilized: Subtitle [{asset_record['language'].upper()}] (Index {idx}) -> {filename}",
                        context=LogContext(
                            component="core.shared.execute_subtitle_extraction",
                            log_path=log_path,
                            silent=True,
                            trace_id="execute_subtitle_extraction",
                            actor=context.get("user"),
                            payload={
                                "stream_index": idx,
                                "language": asset_record["language"],
                                "output_filename": filename,
                            },
                        ),
                    )
                else:
                    report_status(
                        state="fail",
                        message=f"Stabilization failure: Subtitle stream {idx} missing after execution.",
                        context=LogContext(
                            component="core.shared.execute_subtitle_extraction",
                            log_path=log_path,
                            silent=False,
                            trace_id="execute_subtitle_extraction",
                            actor=context.get("user"),
                            payload={"stream_index": idx},
                        ),
                    )

        # EXCEPTION HANDLING & WARNING REPORTING
        # Catches execution exceptions and watchdog timeouts, reporting a warning status and continuing the loop.
        except Exception as e:
            report_status(
                state="warn",
                message=f"Aborted subtitle extraction for stream {idx}: Integrity failure or watchdog timeout.",
                context=LogContext(
                    component="core.shared.execute_subtitle_extraction",
                    log_path=log_path,
                    silent=False,
                    trace_id="execute_subtitle_extraction",
                    actor=context.get("user"),
                    exception=str(e),
                    payload={"stream_index": idx},
                ),
            )

    # SUBTITLE HARVEST COMPLETION REPORT
    # Reports the final completion status and total count of staged subtitle assets.
    report_status(
        state="done",
        message=f"Subtitle harvest successfully completed: {len(generated_files)} assets staged.",
        context=LogContext(
            component="core.shared.execute_subtitle_extraction",
            log_path=log_path,
            silent=False,
            trace_id="execute_subtitle_extraction",
            actor=context.get("user"),
            payload={"staged_assets_count": generated_files},
        ),
    )

    # GENERATED ASSETS MANIFEST RETURN
    # Returns the list of compiled subtitle asset record dictionaries.
    return generated_files
