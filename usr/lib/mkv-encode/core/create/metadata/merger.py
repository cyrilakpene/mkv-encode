import copy
from typing import Any, cast


# SYSTEM UTILITIES SUBSYSTEM: DEEP DICTIONARY MERGING
# This utility recursively merges source dictionaries into target dictionaries,
# handling nested container structures and performing shallow copies on mutable sequences.
# [>] EXECUTING DEEP MERGE
def apply_deep_merge(target: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    """
    Recursively merges source dictionary structures into a target dictionary.

    Args:
        target (dict[str, Any]): The target dictionary to update and merge into.
        source (dict[str, Any]): The source dictionary containing updates to apply.

    Returns:
        dict[str, Any]: The mutated and merged target dictionary reference.
    """
    # SOURCE ITERATION
    # Iterates through each key-value pair in the source dictionary.
    for key, value in source.items():
        # RECURSIVE NESTED DICTIONARY MERGE
        # Recursively merges if both the source value and target value are dictionaries.
        if isinstance(value, dict) and key in target and isinstance(target[key], dict):
            apply_deep_merge(target[key], cast(dict[str, Any], value))
        else:
            # VALUE ASSIGNMENT & SEQUENCE COPYING
            # Assigns the value directly or applies a shallow copy if the value is a list or tuple.
            target[key] = (
                copy.copy(cast(Any, value))
                if isinstance(value, (list, tuple))
                else value
            )

    # MERGED TARGET RETURN
    # Returns the fully updated target dictionary reference.
    return target
