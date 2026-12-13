from typing import Any, cast

from .constants import (
    CONTEXT_CONSTRAINTS,  # type: ignore[import-not-found]
    CRF_PATH,  # type: ignore[import-not-found]
    config_file,  # type: ignore[import-not-found]
    fetch_filtered,  # type: ignore[import-not-found]
)


# ENCODER OPTIMIZATION SUBSYSTEM: BITRATE PLATEAU DETECTION & ROLLING BUFFER ANALYSIS
# This utility updates rolling bitrate history buffers and evaluates rate-distortion deltas against
# context-specific threshold values to determine whether optimization plateaus have been reached.
# [>] EXECUTING BITRATE PLATEAU EVALUATION
def check_bitrate_plateau(
    eval_namespace: dict[str, Any],
    bitrate_history: list[float],
    active_context: str,
) -> bool | None:
    """
    Updates the rolling bitrate history buffer and evaluates whether a bitrate plateau has been reached.

    Args:
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics like bitrate_mbps.
        bitrate_history (list[float]): Rolling buffer history list tracking recent bitrate values.
        active_context (str): String identifier for the current active encoding context or profile.

    Returns:
        bool | None: Plateau state, or None until two valid samples are available.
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

    # HISTORICAL DELTA ANALYSIS & THRESHOLD EVALUATION
    # Evaluates percentage deltas between historical samples against context-specific plateau thresholds.
    if len(bitrate_history) < 2:
        return None

    prev_bitrate, curr_bitrate = bitrate_history
    if prev_bitrate <= 0:
        return None

    delta = abs(curr_bitrate - prev_bitrate) / prev_bitrate
    constraints = CONTEXT_CONSTRAINTS.get(active_context, {})
    raw_threshold = constraints.get("bitrate_plateau_threshold", 0.01)
    threshold = (
        float(raw_threshold) if isinstance(raw_threshold, (int, float)) else 0.01
    )

    return delta < threshold


# ENCODER OPTIMIZATION SUBSYSTEM: QUALITY FLOOR GUARDRAILS & QUANTIZATION PROTECTION
# This utility enforces a 14.0 QP deadband on constant rate factor (CRF) increases
# to prevent quality regression when average quantization parameter (QP) stays in the archival band.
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
    Prevents quality degradation by clamping CRF increases when average QP is at or above 14.0.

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
    # CRF INCREASE & 14.0 QP DEADBAND CHECK
    # Checks if the target is CRF with an 'add' operation and blocks increases when avg_qp >= 14.0.
    if target_key == "crf" and "add" in rule.get("operation", []):
        raw_avg_qp = eval_namespace.get("avg_qp")
        current_avg_qp = float(raw_avg_qp) if raw_avg_qp is not None else 0.0

        # QUALITY DEADBAND CLAMPING & REASON TAGGING
        # Reverts the suggested value to the current value and appends a QP deadband guardrail tag if triggered.
        if current_avg_qp >= 14.0:
            suggested_absolute = current_val
            final_reason = f"{final_reason} [GUARDRAIL: QP_DEADBAND_14.0]"

    # GUARDED VALUES & REASON RETURN
    # Returns the guarded suggested absolute value and the updated reason string.
    return suggested_absolute, final_reason


# ENCODER OPTIMIZATION SUBSYSTEM: CRF DIRECTION LOCK & OSCILLATION GUARDRAIL
# This utility prevents immediate direction reversals on CRF adjustments (such as raising CRF right after
# lowering it) while average QP remains within the archival target window (10.0 to 15.9).
# [>] EXECUTING CRF DIRECTION LOCK EVALUATION
def _apply_crf_direction_lock(
    target_key: str,
    op: Any,
    eval_namespace: dict[str, Any],
    last_crf_direction: str | None,
    suggested_absolute: Any,
    current_val: Any,
    final_reason: str,
) -> tuple[Any, str, str | None]:
    """
    Blocks immediate CRF direction reversals inside the archival QP band while tracking the latest direction.

    Args:
        target_key (str): The target parameter key being evaluated (e.g., 'crf').
        op (Any): The tuning operation being evaluated (e.g., 'add', 'subtract', 'force_set').
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics like avg_qp.
        last_crf_direction (str | None): Previous CRF adjustment direction ('add' or 'subtract') for this context.
        suggested_absolute (Any): The calculated absolute suggested parameter value.
        current_val (Any): The current parameter value before tuning.
        final_reason (str): The current accumulated reason string for the tuning adjustment.

    Returns:
        tuple[Any, str, str | None]: Guarded suggested value, updated reason string, and next recorded CRF direction.
    """
    # NON-CRF BYPASS
    # Returns unchanged values and passes through the existing direction state for non-CRF targets.
    if target_key != "crf":
        return suggested_absolute, final_reason, last_crf_direction

    raw_avg_qp = eval_namespace.get("avg_qp")
    current_avg_qp = float(raw_avg_qp) if raw_avg_qp is not None else 0.0

    # ARCHIVAL QP WINDOW & DIRECTION REVERSAL CHECK
    # Resets lock history on extreme QP excursions outside 10.0..15.9; blocks immediate opposite CRF moves inside it.
    if current_avg_qp < 10.0 or current_avg_qp > 15.9:
        next_direction = str(op) if op in ("add", "subtract") else None
        return suggested_absolute, final_reason, next_direction

    if op == "add" and last_crf_direction == "subtract":
        return (
            current_val,
            f"{final_reason} [GUARDRAIL: CRF_DIRECTION_LOCK]",
            last_crf_direction,
        )

    if op == "subtract" and last_crf_direction == "add":
        return (
            current_val,
            f"{final_reason} [GUARDRAIL: CRF_DIRECTION_LOCK]",
            last_crf_direction,
        )

    next_direction = str(op) if op in ("add", "subtract") else last_crf_direction
    return suggested_absolute, final_reason, next_direction


# ENCODER OPTIMIZATION SUBSYSTEM: BITRATE PLATEAU ENFORCEMENT & HEADROOM EVALUATION
# This utility enforces or bypasses plateau restrictions during encoder optimization based on
# rule priorities, recovery states, plateau states, and P-frame quantization parameter (QP) headroom availability.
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
    Bypasses or enforces plateau restrictions depending on priority levels, recovery conditions, and P-frame QP headroom.

    Args:
        is_plateau (bool): Boolean flag indicating whether a bitrate plateau has been detected.
        rule (dict[str, Any]): Rule configuration dictionary defining priority levels, conditions, and parameters.
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics like p_qp.
        suggested_absolute (Any): The calculated absolute suggested parameter value.
        current_val (Any): The current parameter value before tuning.
        final_reason (str): The current accumulated reason string for the tuning adjustment.

    Returns:
        tuple[Any, str]: A tuple containing the plateau-enforced parameter value and the updated reason string.
    """
    # PLATEAU STATE, PRIORITY & RECOVERY CHECK
    # Checks if a bitrate plateau is active while exempting high-priority rules and transparency recovery rules.
    normalized_condition = str(rule.get("condition", "")).replace("-", "_").lower()
    is_recovery_rule = "needs_transparency_boost == true" in normalized_condition
    if is_plateau and rule.get("priority") != "high" and not is_recovery_rule:
        raw_p_qp = eval_namespace.get("p_qp")
        current_p_qp = float(raw_p_qp) if raw_p_qp is not None else 0.0

        # PROJECT-WIDE QUALITY BASELINE
        # Fetches the CRF baseline from the project standard node and merges it with the profile-specific resolution.
        crf_path = fetch_filtered(
            path=CRF_PATH,
            source=cast(dict[str, Any], config_file),
            patterns=[],
            target_keys=["crf"],
            flatten_atomic=False,
        )

        # P-FRAME QUANTIZATION PARAMETER & HEADROOM EVALUATION
        # Evaluates P-frame QP against the headroom threshold to determine whether to restrict or bypass adjustments.
        if current_p_qp > crf_path:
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
# implementing bitrate plateau detection, quality floor guardrails, CRF direction locks, and boundary clamping.
# [>] EXECUTING GUARDRAIL AND CLAMPING EVALUATION
def apply_guardrails_and_clamping(
    rule_name: str,
    rule: dict[str, Any],
    eval_namespace: dict[str, Any],
    is_plateau: bool | None,
    active_context: str,
    last_crf_direction: str | None = None,
) -> tuple[bool | None, list[dict[str, Any]], str | None]:
    """
    Evaluates rule constraints, bitrate plateaus, quality floors, CRF direction locks, and boundary clamping.

    Args:
        rule_name (str): Identifier name for the optimization rule being evaluated.
        rule (dict[str, Any]): Rule configuration dictionary defining operations, steps, and targets.
        eval_namespace (dict[str, Any]): Evaluation namespace dictionary containing live metrics and parameters.
        is_plateau (bool | None): Plateau status derived once for the current preview.
        active_context (str): String identifier for the current active encoding context or profile.
        last_crf_direction (str | None, optional): Last recorded CRF adjustment direction for this context.

    Returns:
        tuple[bool | None, list[dict[str, Any]], str | None]: Plateau status, structured tuning adjustment list,
            and updated CRF direction state for this context.
    """
    # TARGET RESOLUTION & PARAMETER EXTRACTION
    # Resolves target parameter keys, operations, step scales, and absolute value lists from the rule definition.
    has_explicit_target = "target_key" in rule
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
    updated_crf_direction = last_crf_direction

    # MULTI-VECTOR RULE ITERATION & CALCULATION
    # Iterates over each target key, calculating absolute suggested values based on arithmetic operations and steps.
    for i, target_key in enumerate(targets):
        base_reason = reasons_list[i] if i < len(reasons_list) else reasons_list[0]
        final_reason = str(base_reason)
        key_str = str(target_key)
        normalized_key = key_str.replace("-", "_")

        # CURRENT VALUE RESOLUTION & HYPHEN/UNDERSCORE FALLBACK
        # Checks normalized key first, then raw target key, then hyphenated fallback if present in namespace.
        if normalized_key in eval_namespace:
            current_val = eval_namespace[normalized_key]
        elif key_str in eval_namespace:
            current_val = eval_namespace[key_str]
        else:
            current_val = eval_namespace.get(normalized_key.replace("_", "-"))

        op = ops_list[i] if i < len(ops_list) else ops_list[0]
        st = steps_list[i] if i < len(steps_list) else steps_list[0]
        suggested_absolute = vals_list[i] if i < len(vals_list) else vals_list[0]

        has_tuning_spec = (
            op is not None or st is not None or any(v is not None for v in vals_list)
        )

        if op == "force_set" and suggested_absolute is not None:
            pass
        elif isinstance(current_val, (int, float)) and isinstance(st, (int, float)):
            if op == "add":
                suggested_absolute = round(current_val + st, 2)
            elif op == "subtract":
                suggested_absolute = round(current_val - st, 2)

        # QUALITY FLOOR GUARDRAILS, CRF DIRECTION LOCK, PLATEAU & BOUNDARY CLAMPING
        # Applies 14.0 QP deadband, CRF direction lock, bitrate plateau enforcement, and min/max clamping.
        if has_tuning_spec:
            suggested_absolute, final_reason = _apply_quality_guardrails(
                normalized_key,
                rule,
                eval_namespace,
                suggested_absolute,
                current_val,
                final_reason,
            )

            suggested_absolute, final_reason, updated_crf_direction = (
                _apply_crf_direction_lock(
                    normalized_key,
                    op,
                    eval_namespace,
                    updated_crf_direction,
                    suggested_absolute,
                    current_val,
                    final_reason,
                )
            )

            # BITRATE PLATEAU ENFORCEMENT
            # Applies plateau restrictions and priority-based bypass logic based on available P-frame QP headroom.
            suggested_absolute, final_reason = _apply_plateau_enforcement(
                is_plateau is True,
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
                target=key_str,
                op=op,
            )
        except Exception:
            pass

        # CONSTRAINT MESSAGE VS. VALUE EQUALITY GUARD
        # Emits constraint/alert messages when a triggered rule has no tuning spec, while skipping no-op value matches.
        if not has_tuning_spec:
            action = str(rule.get("action") or "ALERT")
            resolved_target = key_str if has_explicit_target else None
            resolved_current = current_val if has_explicit_target else None
        else:
            if suggested_absolute is None or suggested_absolute == current_val:
                continue
            action = str(rule.get("action") or "TUNE")
            resolved_target = key_str
            resolved_current = current_val

        # TUNING ADJUSTMENT DICTIONARY CAPTURE
        # Appends the structured tuning adjustment or constraint message record to the suggestions buffer.
        suggestions.append(
            {
                "rule": rule_name,
                "target": resolved_target,
                "action": action,
                "operation": op,
                "current_value": resolved_current,
                "suggested_value": suggested_absolute,
                "reason": final_reason,
                "priority": rule.get("priority", "standard"),
            }
        )

    # SUGGESTIONS MANIFEST & CRF DIRECTION RETURN
    # Returns plateau flag, accumulated tuning adjustments, and updated CRF direction state.
    return is_plateau, suggestions, updated_crf_direction
