from typing import Any, cast

from .deviation_analyzer import analyze_parameter_deviations  # type: ignore[import-not-found]
from .justification_prompt import gather_deviation_reasons  # type: ignore[import-not-found]
from .vitals_harvester import harvest_vitals_and_standards  # type: ignore[import-not-found]
from .constants import LogContext, context, log_path, report_status  # type: ignore[import-not-found]


# CONFIGURATION SUBSYSTEM: TECHNICAL JUSTIFICATION SYNTHESIZER & HEURISTIC ALIGNMENT
# Interrogates the variance between 'base' configurations and 'active' overrides, mandating technical
# justification for architectural deviations to ensure audit trail persistence across encoding sessions.
# [>] EXECUTING TECHNICAL REASON SYNTHESIS
def synthesize_technical_reasons(registry: dict[str, Any]) -> dict[str, Any]:
    """Performs multi-pass forensic alignment by interrogating variance between 'base' profile and 'active' state,

    gathering technical rationale, and releasing a sanitized justification node.

    Args:
        registry (dict[str, Any]): Master state tree containing profile and session
          namespaces.

    Returns:
        dict[str, Any]: Reconciled {key: {value, reason}} registry node.
    """
    # PARAMETER DISCOVERY & SCOPE ISOLATION
    # Isolates active profiles, active layers, and session namespaces from the master registry tree.
    profile: dict[str, Any] = registry.get("profile", {})
    active_layer: dict[str, Any] = profile.get("active", {})
    session: dict[str, Any] = registry.get("session", {})

    # STRUCTURAL FLATTENING & KEY-SPACE AGGREGATION
    # Aggregates unique parameter keys across all active subsystems into a flat evaluation list.
    all_keys: list[str] = []
    for sub in active_layer.values():
        if not isinstance(sub, dict):
            continue
        for key in cast(dict[str, Any], sub):
            all_keys.append(key)

    # BASELINE STANDARDS HARVEST
    # Harvests vitals and baseline standard definitions from the session and aggregated keys.
    combined_database = harvest_vitals_and_standards(session, all_keys)

    # PARAMETER DEVIATION ANALYSIS
    # Analyzes variances and parameter state deviations between base profiles and active parameters.
    base_params, active_params, deviations = analyze_parameter_deviations(
        profile, all_keys
    )

    # CONDITIONAL DEVIATION STATUS REPORTING: CONDITIONAL TELEMETRY GATE
    # Guards the status report log so it only executes and outputs when one or more
    # active parameters diverge from the baseline profile standards.
    if deviations:
        report_status(
            state="info",
            message=f"Taking reasons for deviation from the base profile.",
            context=LogContext(
                component="core.shared.synthesize_technical_reasons",
                log_path=log_path,
                trace_id="synthesize_technical_reasons",
                actor=context.get("user"),
            ),
        )

    # OPERATOR JUSTIFICATION GATHERING
    # Prompts for or retrieves manual operator justifications for identified architectural deviations.
    manual_reasons = gather_deviation_reasons(deviations)

    # ARCHITECTURAL RECONCILIATION & FINAL MERGE
    # Reconciles base and active values, attaching tailored or manual justification reasons and building final nodes.
    final_registry_node: dict[str, Any] = {}

    for key, current_val in active_params.items():
        base_node: dict[str, Any] = combined_database.get(key, {})

        if current_val == base_params.get(key):
            reason = base_node.get("reason", "Standard archival vital.")
        else:
            reason_text = manual_reasons.get(
                key, "Optimized for current source complexity."
            )
            reason = f"DEVIATION: {reason_text}"

        final_registry_node[key] = {"value": current_val, "reason": reason}

    # FINAL AUDIT: TELEMETRY SYNC
    # Reports the successful completion and reconciliation count of the justification synthesis process silently.
    report_status(
        state="done",
        message=(
            f"Justification synthesis completed successfully:"
            f" {len(final_registry_node)} architectural nodes resolved."
        ),
        context=LogContext(
            component="core.shared.synthesize_technical_reasons",
            log_path=log_path,
            silent=True,
            trace_id="synthesize_technical_reasons",
            actor=context.get("user"),
            payload={"resolved_nodes": final_registry_node.items()},
        ),
    )

    # RECONCILED REGISTRY NODE RETURN
    # Returns the finalized architectural justification registry node.
    return final_registry_node
