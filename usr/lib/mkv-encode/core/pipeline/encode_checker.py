from typing import Any

from .constants import (
    LogContext,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    report_status,  # type: ignore[import-not-found]
    user_input,  # type: ignore[import-not-found]
    encode_file,  # type: ignore[import-not-found]
)


# PIPELINE SUBSYSTEM: EXISTING ENCODE CHECK & OVERWRITE RECONCILIATION
# This utility checks whether an encode target already exists on disk, prompting the operator
# whether to re-encode or skip, and logging the corresponding decision telemetry.
# [>] EXECUTING EXISTING ENCODE VALIDATION
def check_existing_encode(registry: dict[str, Any]) -> bool:
    """
    Checks whether an encode target already exists on disk, prompting the operator whether to re-encode or skip.

    Args:
        registry (dict[str, Any]): Global registry dictionary containing session state and database paths.

    Returns:
        bool: True if encoding should proceed (either file is missing or user elected to re-encode), otherwise False.
    """
    # SESSION & DATABASE PATH EXTRACTION
    # Extracts the session namespace and resolves the database file path from the registry state.
    session = registry.get("session", {})
    database_path = str(session.get("database_path"))

    # PATH EXISTENCE CHECK GUARD
    # Returns True immediately to proceed if no database path is specified.
    if not database_path or database_path == "None":
        return True

    # DATABASE QUERY & EXISTING ENTRY CHECK
    # Queries the database using get_data to check if the encode entry already exists.
    existing_entry = encode_file.get_data(database_path)

    if not existing_entry:
        return True

    # RE-ENCODE SCHEMA DEFINITION
    # Defines a dynamic boolean schema prompt to ask the operator whether to overwrite an existing encode.
    schema: list[dict[str, Any]] = [
        {
            "key": "re_encode",
            "label": f"Target encode entry already exists in database. Do you want to re-encode",
            "cast": "bool",
            "default": False,
        }
    ]

    # USER INPUT PROMPT INVOCATION
    # Invokes the user input collection engine with strict critical enforcement flags.
    choice = user_input(schema, True, True)

    should_re_encode = choice["re_encode"]

    # OVERWRITE DECISION EVALUATION & TELEMETRY LOGGING
    # Logs the user's election to overwrite the existing file and returns True to proceed with re-encoding.
    if should_re_encode:
        report_status(
            state="info",
            message="User elected to overwrite existing encode entry in database.",
            context=LogContext(
                component="core.pipeline.run_pipeline",
                log_path=log_path,
                silent=True,
                trace_id="run_pipeline",
                actor=context.get("user"),
            ),
        )
        return True

    # SKIP DECISION EVALUATION & TELEMETRY LOGGING
    # Logs the user's election to skip encoding for the existing file and returns False to abort.
    else:
        report_status(
            state="info",
            message="User elected to skip encoding for existing database entry.",
            context=LogContext(
                component="core.pipeline.run_pipeline",
                log_path=log_path,
                silent=True,
                trace_id="run_pipeline",
                actor=context.get("user"),
            ),
        )
        return False
