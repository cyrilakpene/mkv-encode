from typing import Any

from .constants import (
    save_session_to_database,  # type: ignore[import-not-found]
    join_metadata_by_signature,  # type: ignore[import-not-found]
    series_config,  # type: ignore[import-not-found]
)


# SYSTEM UTILITIES SUBSYSTEM: SESSION PERSISTENCE & DATABASE COMMITMENT
# This utility orchestrates session persistence to database storage by delegating to save_session_to_database,
# mapping session data, and passing identity mapping schemas and signature synthesis engines.
# [>] EXECUTING SESSION PERSISTENCE TO DATABASE
def persist_session_to_db(
    current_data: dict[str, Any], existing_session: dict[str, Any], save_flag: bool
) -> None:
    """
    Persists active session data to the database using configured identity mapping schemas and signature engines.

    Args:
        current_data (dict[str, Any]): The current session data dictionary to persist.
        existing_session (dict[str, Any]): The existing session record dictionary containing identity paths.
        save_flag (bool): Flag indicating whether modifications require persistence.

    Returns:
        None
    """
    # SESSION DATABASE DELEGATION & PERSISTENCE INVOCATION
    # Delegates session data, identity paths, mapping schemas, and signature synthesis engines to the underlying database saver.
    save_session_to_database(
        sources={"session": current_data},
        database_path=existing_session.get("identity_path", ""),
        mapping_registry=series_config.SERIES_IDENTITY_MAPPING_SCHEMA,
        synthesis_engine=join_metadata_by_signature,
        signatures={"session": "media_type"},
        has_changed=save_flag,
    )
