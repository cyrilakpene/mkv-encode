from typing import Any, cast

from .loader import load_active_gates  # type: ignore[import-not-found]
from .namespace import build_eval_namespace  # type: ignore[import-not-found]
from .evaluator import evaluate_rule_condition  # type: ignore[import-not-found]
from .constraints import (
    check_bitrate_plateau,  # type: ignore[import-not-found]
    apply_guardrails_and_clamping,  # type: ignore[import-not-found]
)
from .constants import report_status, LogContext, context, log_path, JSONDatabasePipeline, PRIORITY_RANK  # type: ignore[import-not-found]


# ENCODER OPTIMIZATION SUBSYSTEM: SUGGESTION DEDUPLICATION & PRECEDENCE RESOLUTION
# Deduplicates competing suggestions targeting the same encoder parameter by ranking priority
# and rule specificity, while keeping non-targeted items and alert/error entries intact.
# [>] EXECUTING SUGGESTION DEDUPLICATION PASS
def _deduplicate_suggestions(
    suggestions: list[dict[str, Any]],
    global_rule_names: set[str],
) -> list[dict[str, Any]]:
    """
    Deduplicates tuning suggestions targeting the same parameter by preferring higher priority
    and context-specific rules over global fallback rules, while preserving non-tuning alerts/errors.

    Args:
        suggestions (list[dict[str, Any]]): Raw accumulated suggestion records from rule evaluation.
        global_rule_names (set[str]): Rule keys originating from global constraints rather than context adjustments.

    Returns:
        list[dict[str, Any]]: Deduplicated suggestion list in deterministic evaluation order.
    """
    # WINNER TRACKING & PASSTHROUGH BUFFERS
    # Stores the highest-ranked suggestion per normalized target alongside non-collapsed items.
    winners_by_target: dict[str, tuple[tuple[int, int, int], dict[str, Any]]] = {}
    passthrough: list[dict[str, Any]] = []

    # CANDIDATE RANKING & CONFLICT RESOLUTION
    # Evaluates each suggestion and keeps the strongest candidate for each parameter target.
    for index, item in enumerate(suggestions):
        target = item.get("target")
        action = str(item.get("action") or "")

        # NON-TARGETED OR ALERT/ERROR PASSTHROUGH
        # Preserves global alerts, critical errors, and evaluation error entries without collapsing them.
        if not target or action in {"ALERT", "CRITICAL_ERROR", "ERROR"}:
            passthrough.append(item)
            continue

        # TARGET NORMALIZATION & RANK SCORING
        # Normalizes hyphenated parameter names and scores priority, specificity, and appearance order.
        target_key = str(target).replace("-", "_")
        rule_name = str(item.get("rule") or "")
        priority_name = str(item.get("priority") or "standard").lower()

        priority_score = PRIORITY_RANK.get(priority_name, 0)
        specificity_score = 0 if rule_name in global_rule_names else 1
        # Negative index tie-breaker preserves the earlier suggestion when scores match.
        rank = (priority_score, specificity_score, -index)

        existing = winners_by_target.get(target_key)
        if existing is None or rank > existing[0]:
            winners_by_target[target_key] = (rank, item)

    # REASSEMBLE IN ORIGINAL APPEARANCE ORDER
    # Emits winning target adjustments in their original evaluation order alongside passthrough items.
    winning_ids = {id(entry[1]) for entry in winners_by_target.values()}
    deduped: list[dict[str, Any]] = []
    for item in suggestions:
        if id(item) in winning_ids or item in passthrough:
            deduped.append(item)
    return deduped


# ENCODER OPTIMIZATION SUBSYSTEM: TELEMETRY SUGGESTION GENERATION & LOGIC EVALUATION
# Evaluates telemetry manifests against modular logic trees and active gates,
# building evaluation namespaces, resetting window history on timestamp changes,
# testing rule conditions, and generating actionable tuning suggestions.
# [>] EXECUTING SUGGESTIONS GENERATION ENGINE
def generate_suggestions(
    manifest: dict[str, Any],
    profile: dict[str, Any],
    logic_source: dict[str, Any] | JSONDatabasePipeline,
    context_path: str,
) -> tuple[bool | None, list[dict[str, Any]], int]:
    """
    Evaluates telemetry data against a modular logic tree to generate actionable suggestions.

    Args:
        manifest (dict[str, Any]): Telemetry manifest dictionary containing current encode metrics and optional time bounds.
        profile (dict[str, Any]): Active encoding profile dictionary containing base, user, and active parameters.
        logic_source (dict[str, Any] | JSONDatabasePipeline): Logic source data or database pipeline containing active gates.
        context_path (str): Dot-separated string path representing the active context hierarchy.

    Returns:
        tuple[bool | None, list[dict[str, Any]], int]: Plateau status, generated suggestions,
            and the number of target vectors processed for triggered rules.
    """
    # SUGGESTION BUFFER INITIALIZATION: PIPELINE REGISTRY ALLOCATION
    # Initializes the collection buffer for accumulated telemetry optimization records.
    # [>] ALLOCATING SUGGESTION MANIFEST BUFFER
    suggestions: list[dict[str, Any]] = []
    vectors_evaluated = 0

    # ROLLING BUFFER, CRF DIRECTION HISTORY & CONTEXT RESOLUTION
    # Initializes per-context bitrate history and CRF adjustment direction state across runs.
    history_registry: Any = getattr(generate_suggestions, "_history_registry", None)
    if not isinstance(history_registry, dict):
        history_registry = {}
        setattr(generate_suggestions, "_history_registry", history_registry)
    history_registry = cast(dict[str, list[Any]], history_registry)
    if context_path not in history_registry:
        history_registry[context_path] = []
    bitrate_history = history_registry[context_path]

    crf_direction_registry: Any = getattr(
        generate_suggestions, "_crf_direction_registry", None
    )
    if not isinstance(crf_direction_registry, dict):
        crf_direction_registry = {}
        setattr(generate_suggestions, "_crf_direction_registry", crf_direction_registry)
    crf_direction_map = cast(dict[str, str | None], crf_direction_registry)
    last_crf_direction: str | None = crf_direction_map.get(context_path)

    active_context = context_path.split(".")[-1]

    # LOAD RULES & CONSTRAINTS
    # Loads active evaluation gates from the logic source and identifies global warning/error rules.
    # [>] FETCHING ACTIVE GATES & POLICIES
    active_gates = load_active_gates(logic_source, context_path)
    global_rule_names: set[str] = {
        str(name)
        for name, gate in active_gates.items()
        if isinstance(gate, dict)
        and str(cast(dict[str, Any], gate).get("action") or "")
        in {"CRITICAL_ERROR", "WARNING"}
    }

    # BUILD SANITIZED EVALUATION NAMESPACE & RESET HISTORY ON WINDOW CHANGE
    # Constructs the evaluation namespace from manifest and profile, clearing stale bitrate samples
    # when preview start/end timestamps change so scene shifts are not treated as plateaus.
    # [>] BUILDING EVALUATION NAMESPACE
    eval_namespace = build_eval_namespace(manifest, profile)
    start_time = eval_namespace.get("start_time")
    end_time = eval_namespace.get("end_time")
    if start_time is not None or end_time is not None:
        window_registry: Any = getattr(generate_suggestions, "_window_registry", None)
        if not isinstance(window_registry, dict):
            window_registry = {}
            setattr(generate_suggestions, "_window_registry", window_registry)
        window_map = cast(dict[str, tuple[Any, Any]], window_registry)
        current_window = (start_time, end_time)
        if window_map.get(context_path) != current_window:
            bitrate_history.clear()
            window_map[context_path] = current_window

    is_plateau = check_bitrate_plateau(eval_namespace, bitrate_history, active_context)

    # ITERATE THROUGH ACTIVE RULES & EVALUATE CONDITIONS
    # Evaluates each rule condition against the namespace and applies guardrails/clamping on matches.
    # [>] EXECUTING HEURISTIC EVALUATION SCAN
    for rule_name, rule in active_gates.items():
        if not isinstance(rule, dict) or "condition" not in rule:
            continue

        try:
            # CONDITION EVALUATION GATE
            # Computes whether the rule condition triggers against the current evaluation namespace.
            is_triggered, _ = evaluate_rule_condition(
                cast(Any, rule["condition"]), eval_namespace
            )
            if not is_triggered:
                continue

            raw_targets = cast(dict[str, Any], rule).get("target_key", rule_name)
            vectors_evaluated += (
                len(cast(list[Any], raw_targets))
                if isinstance(raw_targets, list)
                else 1
            )

            # PROCESS ARITHMETIC VECTORS & APPLY CONSTRAINTS/GUARDRAILS
            # Applies guardrails, direction locks, plateau checks, and boundary clamping for triggered rules.
            # [>] EVALUATING GUARDRAILS AND VECTOR CLAMPING
            _, rule_suggestions, last_crf_direction = apply_guardrails_and_clamping(
                rule_name,
                cast(dict[str, Any], rule),
                eval_namespace,
                is_plateau,
                active_context,
                last_crf_direction=last_crf_direction,
            )
            crf_direction_map[context_path] = last_crf_direction

            # SUGGESTION BUFFER EXTENSION
            # Appends valid target adjustment records produced by the rule.
            if rule_suggestions:
                suggestions.extend(rule_suggestions)

        # EXCEPTION HANDLING & LOG ERROR REPORTING
        # Logs rule evaluation errors and records an ERROR suggestion entry so failures stay visible.
        except Exception as e:
            # [!] RECOVERY: EVALUATION EXCEPTION CAPTURED
            error_msg = f"Logic Error in rule '{rule_name}': {e}."
            report_status(
                state="fail",
                message=error_msg,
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
            suggestions.append(
                {
                    "rule": rule_name,
                    "target": None,
                    "action": "ERROR",
                    "operation": None,
                    "current_value": None,
                    "suggested_value": None,
                    "reason": error_msg,
                    "priority": "standard",
                }
            )
            continue

    # SUGGESTION PRECEDENCE & DEDUPLICATION PASS
    # Resolves competing suggestions targeting the same encoder parameter while preserving global alerts.
    # [>] DEDUPLICATING COMPETING TARGET SUGGESTIONS
    suggestions = _deduplicate_suggestions(suggestions, global_rule_names)

    # SUGGESTIONS MANIFEST RETURN
    # Returns the combined plateau status and deduplicated suggestion list.
    # [>] RETURNING FINALIZED SUGGESTION MANIFEST
    return is_plateau, suggestions, vectors_evaluated
