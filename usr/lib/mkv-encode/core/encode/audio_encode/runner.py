from typing import Any

from .constants import execute_audio_extraction  # type: ignore[import-not-found]


# AUDITORY SIGNAL RUNNER: PHYSICAL HARVEST EXECUTION
# This utility delegates extraction tasks to the physical execution engine.
# [>] INITIATING PHYSICAL BITSTREAM HARVEST
def execute_audio_harvest(
    context: dict[str, Any], source_path: str, extracted_audio: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Delegates physical extraction to the execute_audio_extraction engine.

    Args:
        context (dict[str, Any]): The operational execution context dictionary.
        source_path (str): Filesystem path to the input media source file.
        extracted_audio (list[dict[str, Any]]): List of audio extraction task dictionaries.

    Returns:
        list[dict[str, Any]]: A collection of stabilized auditory asset records.
    """
    # TASK VALIDATION: EARLY EXIT CHECK
    # Returns an empty list immediately if no extracted audio tasks are provided.
    if not extracted_audio:
        return []

    # EXECUTION DISPATCH: PHYSICAL EXTRACTION
    # Delegates the audio extraction tasks to the core physical execution engine using the provided context and source path.
    return execute_audio_extraction(
        context=context, source_path=source_path, tasks=extracted_audio
    )
