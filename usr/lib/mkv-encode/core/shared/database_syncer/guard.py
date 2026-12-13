# SYSTEM UTILITIES SUBSYSTEM: MUTATION GUARD EVALUATION
# This utility evaluates state mutation flags to short-circuit redundant I/O cycles
# and prevent unnecessary persistence operations when records are already stable.
# [>] EXECUTING MUTATION GUARD EVALUATION
def check_mutation_guard(has_changed: bool) -> bool:
    """
    Evaluates the mutation flag (has_changed) to short-circuit and prevent
    redundant I/O cycles when records are already stable.

    Args:
        has_changed (bool): Flag indicating whether record state or attributes have been mutated.

    Returns:
        bool: True if mutation occurred and persistence is required, False to short-circuit.
    """
    # STABILITY AUDIT CHECK
    # Short-circuits and returns False immediately if no mutations have occurred, avoiding redundant I/O.
    if not has_changed:
        return False

    # MUTATION CONFIRMATION RETURN
    # Returns True to signal that state changes require persistence or further processing cycles.
    return True
