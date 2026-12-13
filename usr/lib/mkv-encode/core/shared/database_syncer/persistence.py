from typing import Any

from .constants import report_status, LogContext, context, log_path, encode_file  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: PERSISTENCE COMMITMENT & BACKUP ROTATION
# This utility coordinates database paths, commits final payloads to storage via encode_file,
# and manages multi-tier backup rotation policies.
# [>] EXECUTING PERSISTENCE COMMITMENT
def commit_to_persistence(database_path: str, final_payload: dict[str, Any]) -> None:
    """
    Handles database path coordination, writes final payloads via encode_file.set_data,
    and manages the 5-tier backup rotation via encode_file.save.

    Args:
        database_path (str): The hierarchical database URI path or filesystem destination.
        final_payload (dict[str, Any]): The fully synthesized payload dictionary to commit.

    Returns:
        None
    """
    # FINALIZATION ANNOUNCEMENT
    # Emits telemetry reporting the initiation of database entry finalization.
    report_status(
        state="info",
        message=f"Finalizing database entry synchronization at: {database_path!r}.",
        context=LogContext(
            component="core.shared.save_session_to_database",
            log_path=log_path,
            silent=False,
            trace_id="save_session_to_database",
            actor=context.get("user"),
            payload={
                "database_path": database_path,
            },
        ),
    )

    # I/O EXECUTION: COMMITTING PAYLOAD TO DISK & BACKUP ROTATION
    # Writes the final payload to the specified database path and triggers 5-tier backup rotation.
    encode_file.set_data(path=database_path, value=final_payload)
    encode_file.save(backup=True, max_backups=5)

    # COMPLETION TELEMETRY: DATABASE SYNCHRONIZED
    # Reports successful database synchronization and backup rotation.
    report_status(
        state="done",
        message=f"Database successfully synchronized and backup rotation complete: {database_path}",
        context=LogContext(
            component="core.shared.save_session_to_database",
            log_path=log_path,
            silent=False,
            trace_id="save_session_to_database",
            actor=context.get("user"),
            payload={
                "database_path": database_path,
                "final_payload": final_payload,
            },
        ),
    )
