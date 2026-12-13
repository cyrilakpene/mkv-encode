from typing import Any

from .constants import execute_subtitle_extraction  # type: ignore[import-not-found]


# TIMED-TEXT SIGNAL RUNNER: PHYSICAL HARVEST EXECUTION
# This utility delegates extraction tasks to the physical execution engine.
# [>] INITIATING PHYSICAL TIMED-TEXT HARVEST
def execute_subtitle_harvest(
    context: dict[str, Any], source_path: str, extracted_subtitle: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Delegates physical extraction to the execute_subtitle_extraction engine.

    Args:
        context (dict[str, Any]): The operational execution context dictionary.
        source_path (str): Filesystem path to the input media source file.
        extracted_subtitle (list[dict[str, Any]]): List of subtitle extraction task dictionaries.

    Returns:
        list[dict[str, Any]]: A collection of stabilized subtitle asset records.
    """
    # TASK VALIDATION: EARLY EXIT CHECK
    # Returns an empty list immediately if no extracted subtitle tasks are provided.
    if not extracted_subtitle:
        return []

    # EXECUTION DISPATCH: PHYSICAL EXTRACTION
    # Delegates the subtitle extraction tasks to the core physical execution engine using the provided context and source path.
    return execute_subtitle_extraction(
        context=context, source_path=source_path, tasks=extracted_subtitle
    )
