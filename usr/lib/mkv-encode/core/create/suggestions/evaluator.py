from collections import defaultdict
from typing import Any


# EVALUATION SUBSYSTEM: RULE CONDITION EVALUATOR
# This utility sanitizes logical rule condition strings, normalizes operators and boolean literals,
# and safely evaluates them against a provided evaluation namespace dictionary.
# [>] EVALUATING RULE CONDITION
def evaluate_rule_condition(
    condition: str, eval_namespace: dict[str, Any]
) -> tuple[bool, str]:
    """
    Sanitizes and evaluates a logical rule condition string against an evaluation namespace.

    Args:
        condition (str): The raw logical condition string (e.g., using '&&', '||', or dashes).
        eval_namespace (dict[str, Any]): A dictionary containing variables and metrics for expression evaluation.

    Returns:
        tuple[bool, str]: A tuple containing the boolean evaluation result and the sanitized condition string.
    """
    # SANITIZE AND NORMALIZE CONDITION STRING
    # Replaces JavaScript-style logical operators and boolean literals with Python equivalents.
    clean_condition = (
        condition.replace("&&", " and ")
        .replace("||", " or ")
        .replace("true", "True")
        .replace("false", "False")
    )

    # NORMALIZE HYPHENS
    # Replaces hyphens with underscores if dictionary lookup syntax is absent from the condition.
    if "get(" not in clean_condition:
        clean_condition = clean_condition.replace("-", "_")

    # SAFELY EVALUATE CONDITION
    # Executes the sanitized condition string with missing variables resolving to None.
    # This keeps unavailable telemetry or profile fields as false predicates instead of
    # turning a missing key into an evaluation error.
    missing_safe_namespace = defaultdict(lambda: None, eval_namespace)
    is_triggered = bool(
        eval(
            clean_condition,
            {"__builtins__": {}, "m": missing_safe_namespace},
            missing_safe_namespace,
        )
    )
    return is_triggered, clean_condition
