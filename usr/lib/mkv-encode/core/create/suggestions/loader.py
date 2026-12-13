from typing import Any, cast

from .constants import base_config, fetch_filtered  # type: ignore[import-not-found]


# CONFIG AND POLICY SUBSYSTEM: ACTIVE GATES LOADER
# This utility loads global rule configurations and context-specific adjustments from database paths and sources,
# merging them into a unified dictionary of active gates for policy evaluation.
# [>] LOADING ACTIVE GATES CONFIGURATION
def load_active_gates(logic_source: Any, context_path: str) -> dict[str, object]:
    """
    Loads and merges global rules and context-specific adjustments into a unified active gates dictionary.

    Args:
        logic_source (Any): The source object or handle used for data fetching and filtering.
        context_path (str): The file path or database reference for context-specific adjustments.

    Returns:
        dict[str, object]: A merged dictionary containing all active global and contextual gate rules.
    """
    # FETCH GLOBAL RULES
    # Retrieves global rule configurations from the suggestions database path using filtered pattern matching.
    raw_global_rules = fetch_filtered(
        path=base_config.DATABASE_PATHS["suggestions_path"],
        source=logic_source,
        patterns=["//_"],
        target_keys=[],
        global_merge=True,
    )
    global_rules: dict[str, object] = (
        cast(dict[str, object], raw_global_rules)
        if isinstance(raw_global_rules, dict)
        else {}
    )

    # FETCH CONTEXT DATA
    # Retrieves contextual adjustment data from the specified context path using filtered pattern matching.
    raw_context_data = fetch_filtered(
        path=context_path,
        source=logic_source,
        patterns=["//_"],
        target_keys=["adjustments"],
        global_merge=True,
    )
    context_data: dict[str, Any] = (
        cast(dict[str, Any], raw_context_data)
        if isinstance(raw_context_data, dict)
        else {}
    )

    # EXTRACT ADJUSTMENTS & MERGE DICTIONARIES
    # Extracts the adjustments sub-dictionary from context data (falling back to the full context data if absent)
    # and combines global rules and context rules into a final unified dictionary.
    raw_context_rules = context_data.get("adjustments", context_data)
    context_rules: dict[str, object] = (
        cast(dict[str, object], raw_context_rules)
        if isinstance(raw_context_rules, dict)
        else {}
    )
    return {**global_rules, **context_rules}
