from typing import Any

from .constants import synchronize_schema_by_rules  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: DATABASE SKIP & EXPRESS LANE BYPASS
# This utility manages database skip procedures, activating express lane processing
# to bypass manual entry while synchronizing schema attribute mappings.
# [>] EXECUTING DATABASE SKIP HANDLER
def handle_database_skip(
    source: dict[str, Any],
    existing_data: dict[str, Any],
    mapping: dict[str, Any],
) -> tuple[dict[str, Any], bool]:
    """
    Manages database skip procedures, activating express lane processing and synchronizing schema mappings.

    Args:
        source (dict[str, Any]): The source data dictionary.
        existing_data (dict[str, Any]): The existing data dictionary.
        mapping (dict[str, Any]): The attribute mapping dictionary.

    Returns:
        tuple[dict[str, Any], bool]: A tuple containing the updated source dictionary and a False mutation flag.
    """
    # SCHEMA ALIGNMENT & RULE SYNCHRONIZATION
    # Synchronizes schema mapping rules against identity records without flagging modifications.
    synced_data, _, _ = synchronize_schema_by_rules(
        master_dict=source,
        existing_data=existing_data,
        mapping=mapping,
    )

    # STATE COMMITMENT & SILENT CONTINUATION
    # Updates the source dictionary with synchronized data and returns a False mutation flag to skip persistence.
    source.update(synced_data)
    return source, False
