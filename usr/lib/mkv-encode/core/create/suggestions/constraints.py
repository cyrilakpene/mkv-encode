from typing import Any, cast

from .constants import CONTEXT_CONSTRAINTS  # type: ignore[import-not-found]


# ENCODER OPTIMIZATION SUBSYSTEM: BITRATE PLATEAU DETECTION & ROLLING BUFFER ANALYSIS
# This utility updates rolling bitrate history buffers and evaluates rate-distortion deltas against
# context-specific threshold values to determine whether optimization plateaus have been reached.
# [>] EXECUTING BITRATE PLATEAU EVALUATION
def _check_bitrate_plateau(
    eval_namespace: dict[str, Any],
    bitrate_history: list[float],
    active_context: str,
) -> bool:
    """
    Updates the rolling bitrate history buffer and evaluates whether a bitrate plateau has been reached.

    Args:
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics like bitrate_mbps.
        bitrate_history (list[float]): Rolling buffer history list tracking recent bitrate values.
        active_context (str): String identifier for the current active encoding context or profile.

    Returns:
        bool: True if a bitrate plateau is detected based on delta thresholds, otherwise False.
    """
    # CURRENT BITRATE EXTRACTION & BUFFER UPDATE
    # Extracts the current bitrate from the evaluation namespace and appends it to the rolling history buffer.
    current_bitrate = eval_namespace.get("bitrate_mbps", 0)
    if not current_bitrate or current_bitrate == 0:
        exec_telemetry = cast(
            list[Any] | tuple[Any, ...] | None,
            eval_namespace.get("execution_telemetry"),
        )
        if isinstance(exec_telemetry, (list, tuple)) and len(exec_telemetry) > 3:
            try:
                current_bitrate = float(exec_telemetry[3])
            except (ValueError, TypeError):
                current_bitrate = eval_namespace.get("preview_bps_raw", 0)
        else:
            current_bitrate = eval_namespace.get("preview_bps_raw", 0)

    bitrate_history.append(float(current_bitrate))

    # ROLLING BUFFER WINDOW TRUNCATION
    # Truncates the bitrate history buffer to maintain a rolling window of recent telemetry samples.
    if len(bitrate_history) > 2:
        bitrate_history.pop(0)

    is_plateau = False

    # HISTORICAL DELTA ANALYSIS & THRESHOLD EVALUATION
    # Evaluates percentage deltas between historical samples against context-specific plateau thresholds.
    if len(bitrate_history) == 2:
        prev_bitrate = bitrate_history[0]
        curr_bitrate = bitrate_history[1]

        if prev_bitrate > 0:
            delta = abs(curr_bitrate - prev_bitrate) / prev_bitrate
            constraints = CONTEXT_CONSTRAINTS.get(active_context, {})
            raw_threshold = constraints.get("bitrate_plateau_threshold", 0.01)
            threshold = (
                float(raw_threshold)
                if isinstance(raw_threshold, (int, float))
                else 0.01
            )

            # PLATEAU CONDITION CHECK
            # Flags a plateau state if the calculated bitrate delta falls below the configured threshold.
            if delta < threshold:
                is_plateau = True

    # PLATEAU STATUS FLAG RETURN
    # Returns the boolean plateau evaluation indicator.
    return is_plateau


# ENCODER OPTIMIZATION SUBSYSTEM: QUALITY FLOOR GUARDRAILS & QUANTIZATION PROTECTION
# This utility enforces quality floor guardrails on constant rate factor (CRF) adjustments
# to prevent excessive degradation when average quantization parameter (QP) thresholds are reached.
# [>] EXECUTING QUALITY GUARDRAIL EVALUATION
def _apply_quality_guardrails(
    target_key: str,
    rule: dict[str, Any],
    eval_namespace: dict[str, Any],
    suggested_absolute: Any,
    current_val: Any,
    final_reason: str,
) -> tuple[Any, str]:
    """
    Prevents quality degradation by clamping CRF increases if average quantization parameter floors are reached.

    Args:
        target_key (str): The target parameter key being evaluated (e.g., 'crf').
        rule (dict[str, Any]): Rule configuration dictionary defining operations and parameters.
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics like avg_qp.
        suggested_absolute (Any): The calculated absolute suggested parameter value.
        current_val (Any): The current parameter value before tuning.
        final_reason (str): The current accumulated reason string for the tuning adjustment.

    Returns:
        tuple[Any, str]: A tuple containing the guarded parameter value and the updated reason string.
    """
    # CRF INCREASE & QUANTIZATION PARAMETER CHECK
    # Checks if the target is CRF with an 'add' operation and evaluates average QP against the threshold.
    if target_key == "crf" and "add" in rule.get("operation", []):
        current_avg_qp = eval_namespace.get("avg_qp", 0.0)

        # QUALITY FLOOR CLAMPING & REASON TAGGING
        # Reverts the suggested value to the current value and appends a quality floor guardrail tag if breached.
        if current_avg_qp >= 15.9:
            suggested_absolute = current_val
            final_reason = f"{final_reason} [GUARDRAIL: QUALITY_FLOOR_REACHED]"

    # GUARDED VALUES & REASON RETURN
    # Returns the guarded suggested absolute value and the updated reason string.
    return suggested_absolute, final_reason


# ENCODER OPTIMIZATION SUBSYSTEM: BITRATE PLATEAU ENFORCEMENT & HEADROOM EVALUATION
# This utility enforces or bypasses bitrate plateau restrictions during encoder optimization based on
# rule priorities, plateau states, and P-frame quantization parameter (QP) headroom availability.
# [>] EXECUTING PLATEAU ENFORCEMENT EVALUATION
def _apply_plateau_enforcement(
    is_plateau: bool,
    rule: dict[str, Any],
    eval_namespace: dict[str, Any],
    suggested_absolute: Any,
    current_val: Any,
    final_reason: str,
) -> tuple[Any, str]:
    """
    Bypasses or enforces plateau restrictions depending on priority levels and P-frame QP headroom.

    Args:
        is_plateau (bool): Boolean flag indicating whether a bitrate plateau has been detected.
        rule (dict[str, Any]): Rule configuration dictionary defining priority levels and parameters.
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics like p_qp.
        suggested_absolute (Any): The calculated absolute suggested parameter value.
        current_val (Any): The current parameter value before tuning.
        final_reason (str): The current accumulated reason string for the tuning adjustment.

    Returns:
        tuple[Any, str]: A tuple containing the plateau-enforced parameter value and the updated reason string.
    """
    # PLATEAU STATE & PRIORITY CHECK
    # Checks if a bitrate plateau is active and ensures the rule priority is not set to high.
    if is_plateau and rule.get("priority") != "high":
        current_p_qp = float(eval_namespace.get("p_qp", 0.0))

        # P-FRAME QUANTIZATION PARAMETER & HEADROOM EVALUATION
        # Evaluates P-frame QP against the headroom threshold to determine whether to restrict or bypass adjustments.
        if current_p_qp > 10.0:
            suggested_absolute = current_val
            final_reason = f"{final_reason} [STATE: BITRATE_PLATEAU]"
        else:
            final_reason = f"{final_reason} [PLATEAU_BYPASS: HEADROOM_AVAILABLE]"

    # ENFORCED VALUES & REASON RETURN
    # Returns the plateau-enforced suggested absolute value and the updated reason string.
    return suggested_absolute, final_reason


# ENCODER OPTIMIZATION SUBSYSTEM: CONTEXT BOUNDARY CLAMPING & PARAMETER LIMITS
# This utility clamps suggested absolute encoder parameter values against context-specific
# minimum and maximum boundary thresholds, appending limit reason codes when boundaries are enforced.
# [>] EXECUTING BOUNDARY CLAMPING EVALUATION
def _apply_boundary_clamping(
    normalized_key: str,
    active_context: str,
    suggested_absolute: Any,
    final_reason: str,
) -> tuple[Any, str]:
    """
    Clamps suggested absolute values against context-specific minimum and maximum boundary limits.

    Args:
        normalized_key (str): The normalized string key for the target parameter being clamped.
        active_context (str): String identifier for the current active encoding context or profile.
        suggested_absolute (Any): The calculated absolute suggested parameter value.
        final_reason (str): The current accumulated reason string for the tuning adjustment.

    Returns:
        tuple[Any, str]: A tuple containing the clamped parameter value and the updated reason string.
    """
    # CONTEXT CONSTRAINTS EXTRACTION
    # Retrieves context-specific constraints and limit dictionaries for the normalized parameter key.
    context_constraints: dict[str, Any] = CONTEXT_CONSTRAINTS.get(active_context, {})
    limit_value = context_constraints.get(normalized_key)
    limit: dict[str, Any] | None = (
        cast(dict[str, Any], limit_value) if isinstance(limit_value, dict) else None
    )

    # LIMIT EXTRACTION & BOUNDARY PARSING
    # Extracts raw minimum and maximum limits, converting valid numeric entries into float bounds.
    if limit is not None and isinstance(suggested_absolute, (int, float)):
        min_limit_raw: Any = limit.get("min", -float("inf"))
        max_limit_raw = limit.get("max", float("inf"))
        min_limit: float | None = (
            float(min_limit_raw) if isinstance(min_limit_raw, (int, float)) else None
        )
        max_limit: float | None = (
            float(max_limit_raw) if isinstance(max_limit_raw, (int, float)) else None
        )

        # MINIMUM BOUNDARY CHECK & CLAMPING
        # Clamps the suggested value to the minimum limit and appends a minimum limit reason tag if breached.
        if min_limit is not None and suggested_absolute < min_limit:
            suggested_absolute = min_limit
            label = limit.get("label", "BOUND")
            final_reason = f"{final_reason} [LIMIT: {label}_MIN]"

        # MAXIMUM BOUNDARY CHECK & CLAMPING
        # Clamps the suggested value to the maximum limit and appends a maximum limit reason tag if breached.
        elif max_limit is not None and suggested_absolute > max_limit:
            suggested_absolute = max_limit
            label = limit.get("label", "BOUND")
            final_reason = f"{final_reason} [LIMIT: {label}_MAX]"

    # CLAMPED VALUES & REASON RETURN
    # Returns the clamped suggested absolute value and the updated reason string.
    return suggested_absolute, final_reason


# ENCODER OPTIMIZATION SUBSYSTEM: GUARDRAIL ENFORCEMENT & PARAMETER CLAMPING
# This utility evaluates encoder tuning rules against dynamic evaluation namespaces and history buffers,
# implementing bitrate plateau detection, quality floor guardrails, and context boundary clamping.
# [>] EXECUTING GUARDRAIL AND CLAMPING EVALUATION
def apply_guardrails_and_clamping(
    rule_name: str,
    rule: dict[str, Any],
    eval_namespace: dict[str, Any],
    bitrate_history: list[float],
    active_context: str,
) -> tuple[bool, list[dict[str, Any]]]:
    """
    Evaluates rule constraints, bitrate plateaus, quality floors, and boundary clamping for encoder tuning.

    Args:
        rule_name (str): Identifier name for the optimization rule being evaluated.
        rule (dict[str, Any]): Rule configuration dictionary defining operations, steps, and targets.
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics and parameters.
        bitrate_history (list[float]): Rolling buffer history list tracking recent bitrate values.
        active_context (str): String identifier for the current active encoding context or profile.

    Returns:
        tuple[bool, list[dict[str, Any]]]: Contains plateau value and a list of structured tuning adjustment dictionaries for all evaluated targets.
    """
    # BITRATE PLATEAU DETECTION: ROLLING BUFFER ANALYSIS
    # Analyzes recent bitrate metrics against historical buffers to detect optimization plateaus.
    is_plateau = _check_bitrate_plateau(eval_namespace, bitrate_history, active_context)

    # TARGET RESOLUTION & PARAMETER EXTRACTION
    # Resolves target parameter keys, operations, step scales, and absolute value lists from the rule definition.
    raw_target = rule.get("target_key", rule_name)
    targets: list[Any] = (
        cast(list[Any], raw_target) if isinstance(raw_target, list) else [raw_target]
    )

    raw_ops = rule.get("operation")
    raw_steps = rule.get("step")
    raw_vals = rule.get("values", [rule.get("value")])
    raw_reasons = rule.get("reasons", rule.get("reason", "Standard optimization pass."))

    ops_list: list[Any] = (
        cast(list[Any], raw_ops) if isinstance(raw_ops, list) else [raw_ops]
    )
    steps_list: list[Any] = (
        cast(list[Any], raw_steps) if isinstance(raw_steps, list) else [raw_steps]
    )
    vals_list: list[Any] = (
        cast(list[Any], raw_vals) if isinstance(raw_vals, list) else [raw_vals]
    )
    reasons_list: list[Any] = (
        cast(list[Any], raw_reasons) if isinstance(raw_reasons, list) else [raw_reasons]
    )

    # SUGGESTION ACCUMULATOR: MULTI-VECTOR BUFFER INITIALIZATION
    # Initializes an accumulator list to store tuning adjustments across all evaluated target vectors.
    suggestions: list[dict[str, Any]] = []

    # MULTI-VECTOR RULE ITERATION & CALCULATION
    # Iterates over each target key, calculating absolute suggested values based on arithmetic operations and steps.
    for i, target_key in enumerate(targets):
        base_reason = reasons_list[i] if i < len(reasons_list) else reasons_list[0]
        final_reason = str(base_reason)
        normalized_key = target_key.replace("-", "_")

        current_val = eval_namespace.get(normalized_key, eval_namespace.get(target_key))

        op = ops_list[i] if i < len(ops_list) else ops_list[0]
        st = steps_list[i] if i < len(steps_list) else steps_list[0]
        suggested_absolute = vals_list[i] if i < len(vals_list) else vals_list[0]

        if op == "force_set" and suggested_absolute is not None:
            pass
        elif isinstance(current_val, (int, float)) and isinstance(st, (int, float)):
            if op == "add":
                suggested_absolute = round(current_val + st, 2)
            elif op == "subtract":
                suggested_absolute = round(current_val - st, 2)

        # QUALITY FLOOR GUARDRAILS (CRF & avg_qp)
        # Enforces quality floor constraints to prevent undesirable artifacting when quantization floors are reached.
        suggested_absolute, final_reason = _apply_quality_guardrails(
            target_key,
            rule,
            eval_namespace,
            suggested_absolute,
            current_val,
            final_reason,
        )

        # BITRATE PLATEAU ENFORCEMENT
        # Applies plateau restrictions and priority-based bypass logic based on available P-frame QP headroom.
        suggested_absolute, final_reason = _apply_plateau_enforcement(
            is_plateau,
            rule,
            eval_namespace,
            suggested_absolute,
            current_val,
            final_reason,
        )

        # CONTEXT BOUNDARY CLAMPING (MIN / MAX LIMITS)
        # Clamps parameter values against context-specific minimum and maximum boundary thresholds.
        suggested_absolute, final_reason = _apply_boundary_clamping(
            normalized_key, active_context, suggested_absolute, final_reason
        )

        # DYNAMIC REASON TEMPLATE FORMATTING
        # Formats the reason template with runtime current and suggested values.
        try:
            final_reason = final_reason.format(
                current_val=current_val,
                suggested_absolute=suggested_absolute,
                target=target_key,
                op=op,
            )
        except Exception:
            pass

        # NO-CHANGE VALUE EQUALITY GUARD
        # Skips suggestion recording if the calculated parameter value matches the current value exactly.
        if suggested_absolute == current_val:
            continue

        # TUNING ADJUSTMENT DICTIONARY CAPTURE
        # Appends the structured tuning adjustment record to the suggestions buffer.
        suggestions.append(
            {
                "rule": rule_name,
                "target": target_key,
                "action": rule.get("action", "TUNE"),
                "operation": op,
                "current_value": current_val,
                "suggested_value": suggested_absolute,
                "reason": final_reason,
                "priority": rule.get("priority", "standard"),
            }
        )

    # SUGGESTIONS MANIFEST RETURN
    # Returns the accumulated list of valid tuning adjustments for downstream orchestrators.
    return is_plateau, suggestions
