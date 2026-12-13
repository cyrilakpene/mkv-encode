import os
from typing import Any

from .builders import build_audio_extraction_cmd  # type: ignore[import-not-found]
from .runner import execute_audio_task  # type: ignore[import-not-found]
from .telemetry import compile_asset_record  # type: ignore[import-not-found]
from .constants import report_status, LogContext, log_path  # type: ignore[import-not-found]


# AUDIO SUBSYSTEM: ATOMIC AUDIO EXTRACTION ORCHESTRATION & ASSET COMPILATION
# This utility orchestrates the atomic extraction and transcoding of multiple audio bitstreams
# using hardened system gateways, compiling asset records upon successful completion and reporting telemetry status.
# [>] EXECUTING AUDIO EXTRACTION SUITE
def execute_audio_extraction(
    context: dict[str, Any], source_path: str, tasks: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Executes the physical extraction of auditory bitstreams using the hardened system gateway.

    Args:
        context (dict[str, Any]): The runtime execution context dictionary for session management.
        source_path (str): Filesystem path to the input media source file.
        tasks (list[dict[str, Any]]): List of audio extraction task dictionaries specifying indices, languages, and transcode parameters.

    Returns:
        list[dict[str, Any]]: A list of compiled asset record dictionaries for successfully extracted audio streams.
    """
    # EXTRACTION SUITE INITIATION REPORT
    # Reports the start of the atomic audio extraction batch process for the specified task count.
    report_status(
        state="task",
        message=f"Initiating atomic extraction: {len(tasks)} bitstreams.",
        context=LogContext(
            component="core.shared.execute_audio_extraction",
            log_path=log_path,
            silent=True,
            trace_id="execute_audio_extraction",
            actor=context.get("user"),
            payload={
                "total_tasks": len(tasks),
                "source_path": source_path,
            },
        ),
    )

    generated_files: list[dict[str, Any]] = []
    source_dir: str = os.path.dirname(source_path)

    # TASK ITERATION & EXTRACTION LOOP
    # Iterates over each audio task, assembling commands, executing extraction, and compiling asset records.
    for task in tasks:
        idx = task["index"]
        lang = task["language"].upper()
        output_path = os.path.join(source_dir, task["output_name"])

        cmd = build_audio_extraction_cmd(source_path, idx, task, output_path)

        # SUBPROCESS EXECUTION & ASSET COMPILATION
        # Executes the audio task command and compiles an asset record if the process succeeds and output exists.
        try:
            result = execute_audio_task(context, cmd)

            if result and result.returncode == 0:
                if os.path.exists(output_path):
                    asset_record = compile_asset_record(
                        context, output_path, idx, lang, task
                    )
                    generated_files.append(asset_record)

                    report_status(
                        state="item",
                        message=f"Stabilized: [{lang}] (Index {idx}) -> {task['output_name']}",
                        context=LogContext(
                            component="core.shared.execute_audio_extraction",
                            log_path=log_path,
                            silent=True,
                            trace_id="execute_audio_extraction",
                            actor=context.get("user"),
                            payload={
                                "stream_index": idx,
                                "language": lang,
                                "output_name": task["output_name"],
                            },
                        ),
                    )
        except Exception:
            continue

    # AUDIO SUITE FINALIZATION REPORT
    # Reports the final count of successfully staged audio assets.
    report_status(
        state="done",
        message=f"Audio suite finalized: {len(generated_files)} assets staged.",
        context=LogContext(
            component="core.shared.execute_audio_extraction",
            log_path=log_path,
            silent=False,
            trace_id="execute_audio_extraction",
            actor=context.get("user"),
            payload={
                "staged_assets": generated_files,
            },
        ),
    )

    # GENERATED ASSETS MANIFEST RETURN
    # Returns the list of compiled asset records.
    return generated_files
