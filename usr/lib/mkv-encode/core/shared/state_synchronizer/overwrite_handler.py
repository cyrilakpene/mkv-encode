from typing import Any


# SYSTEM UTILITIES SUBSYSTEM: DATABASE OVERWRITE & STATE RESET
# This utility handles database overwrite procedures by discarding existing registry data
# and forcing manual entry protocols with an active mutation flag.
# [>] EXECUTING DATABASE OVERWRITE HANDLER
def handle_database_overwrite(
    source: dict[str, Any],
) -> tuple[dict[str, Any], bool]:
    """
    Handles database overwrite procedures, discarding existing registry data and forcing manual entry protocols.

    Args:
        source (dict[str, Any]): The source data dictionary.

    Returns:
        tuple[dict[str, Any], bool]: A tuple containing the source dictionary and a forced True mutation flag.
    """
    # STATE COMMITMENT & MUTATION ENFORCEMENT
    # Returns the source dictionary with a forced True mutation flag to ensure persistence and manual entry execution.
    return source, True
