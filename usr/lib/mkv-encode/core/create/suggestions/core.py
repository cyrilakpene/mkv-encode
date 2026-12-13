from typing import Any, cast

from .loader import load_active_gates  # type: ignore[import-not-found]
from .namespace import build_eval_namespace  # type: ignore[import-not-found]
from .evaluator import evaluate_rule_condition  # type: ignore[import-not-found]
from .constraints import apply_guardrails_and_clamping  # type: ignore[import-not-found]
from .constants import report_status, LogContext, context, log_path, JSONDatabasePipeline  # type: ignore[import-not-found]


# ENCODER OPTIMIZATION SUBSYSTEM: TELEMETRY SUGGESTION GENERATION & LOGIC EVALUATION
# This utility evaluates telemetry manifests against modular logic trees and active gates,
# building evaluation namespaces, testing rule conditions, and generating actionable tuning suggestions.
# [>] EXECUTING SUGGESTIONS GENERATION ENGINE
def generate_suggestions(
    manifest: dict[str, Any],
    profile: dict[str, Any],
    logic_source: dict[str, Any] | JSONDatabasePipeline,
    context_path: str,
) -> tuple[bool, list[dict[str, Any]]]:
    """
    Evaluates telemetry data against a modular logic tree to generate actionable suggestions.

    Args:
        manifest (dict[str, Any]): Telemetry manifest dictionary containing current encode metrics.
        logic_source (dict[str, Any] | JSONDatabasePipeline): Logic source data or database pipeline containing active gates.
        context_path (str): Dot-separated string path representing the active context hierarchy.

    Returns:
        tuple[bool, list[dict[str, Any]]]: Contains plateau value and a list of generated suggestion dictionaries resulting
            from rule evaluations.
    """
    # SUGGESTION BUFFER INITIALIZATION: PIPELINE REGISTRY ALLOCATION
    # Initializes the collection buffer for accumulated telemetry optimization records.
    # [>] ALLOCATING SUGGESTION MANIFEST BUFFER
    suggestions: list[dict[str, Any]] = []

    # ROLLING BUFFER & CONTEXT RESOLUTION
    # Initializes the bitrate history tracking list and extracts the active profile identifier.
    history_registry: Any = getattr(generate_suggestions, "_history_registry", None)
    if not isinstance(history_registry, dict):
        history_registry = {}
        setattr(generate_suggestions, "_history_registry", history_registry)
    history_registry = cast(dict[str, list[Any]], history_registry)
    if context_path not in history_registry:
        history_registry[context_path] = []
    bitrate_history = history_registry[context_path]
    active_context = context_path.split(".")[-1]

    # LOAD RULES & CONSTRAINTS
    # Loads active evaluation gates from the logic source based on the specified context path.
    # [>] FETCHING ACTIVE GATES & POLICIES
    active_gates = load_active_gates(logic_source, context_path)

    # BUILD SANITIZED EVALUATION NAMESPACE & VECTOR MAPS
    # Constructs and normalizes the evaluation namespace from the telemetry manifest.
    # [>] BUILDING EVALUATION NAMESPACE
    eval_namespace = build_eval_namespace(manifest, profile)
    is_plateau = False

    # ITERATE THROUGH ACTIVE RULES & EVALUATE CONDITIONS
    # Iterates over each rule in active gates, validating rule structures and testing conditions.
    # [>] EXECUTING HEURISTIC EVALUATION SCAN
    for rule_name, rule in active_gates.items():
        if not isinstance(rule, dict) or "condition" not in rule:
            continue

        try:
            # CONDITION EVALUATION GATE
            # Safely computes boolean trigger state against the live namespace.
            is_triggered, _ = evaluate_rule_condition(
                cast(Any, rule["condition"]), eval_namespace
            )
            if not is_triggered:
                continue

            # PROCESS ARITHMETIC VECTORS & APPLY CONSTRAINTS/GUARDRAILS
            # Passes triggered rules to the guardrail and clamping processor to yield vector suggestions.
            # [>] EVALUATING GUARDRAILS AND VECTOR CLAMPING
            rule_plateau, rule_suggestions = apply_guardrails_and_clamping(
                rule_name,
                cast(dict[str, Any], rule),
                eval_namespace,
                bitrate_history,
                active_context,
            )
            is_plateau = is_plateau or rule_plateau

            # SUGGESTION BUFFER EXTENSION
            # Extends the primary suggestion registry with all validated target records from the rule.
            if rule_suggestions:
                suggestions.extend(rule_suggestions)

        # EXCEPTION HANDLING & LOG ERROR REPORTING
        # Catches logic evaluation exceptions, reporting failure telemetry with comprehensive context payloads.
        except Exception as e:
            # [!] RECOVERY: EVALUATION EXCEPTION CAPTURED
            report_status(
                state="fail",
                message=f"Logic Error in rule '{rule_name}': {e}.",
                context=LogContext(
                    component="core.create.suggestions",
                    log_path=log_path,
                    silent=True,
                    trace_id="suggestions",
                    actor=context.get("user"),
                    exception=str(e),
                    payload={
                        "rule_name": rule_name,
                    },
                ),
            )
            continue

    # SUGGESTIONS MANIFEST RETURN
    # Returns the list of accumulated tuning suggestions for pipeline reporting.
    # [>] RETURNING FINALIZED SUGGESTION MANIFEST
    return is_plateau, suggestions
