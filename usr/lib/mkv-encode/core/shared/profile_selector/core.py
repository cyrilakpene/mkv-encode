from typing import Any

from .dna_evaluator import evaluate_dna  # type: ignore[import-not-found]
from .resolver import resolve_subtypes  # type: ignore[import-not-found]
from .orchestrator import prompt_profile_selection  # type: ignore[import-not-found]
from .constants import report_status, LogContext, context, log_path, JSONDatabasePipeline  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: PROFILE SELECTOR ORCHESTRATION
# This utility evaluates media forensic probes to determine root color-space branches,
# polls available sub-types, and orchestrates interactive profile selection.
# [>] EXECUTING PROFILE SELECTOR
def run_profile_selector(
    probe: dict[str, Any],
    config: JSONDatabasePipeline,
) -> dict[str, str | None]:
    """
    Evaluates media vitals to present a filtered selection of encoding profiles.

    Args:
        probe (dict[str, Any]): The forensic metadata dictionary containing stream vitals.
        config (JSONDatabasePipeline): The database configuration pipeline instance.

    Returns:
        dict[str, str | None]: A dictionary containing the resolved category and selected profile.
    """
    # DNA EVALUATION & MASTER ROOT RESOLUTION
    # Evaluates forensic metadata to identify the root color-space architectural branch.
    root_key = evaluate_dna(probe)

    # STATUS REPORTING: FORENSIC MATCH
    # Reports the successful identification of the master root key in silent mode.
    report_status(
        state="item",
        message=f"Forensic match: Identified master root architectural branch as {root_key!r}.",
        context=LogContext(
            component="core.shared.run_profile_selector",
            log_path=log_path,
            silent=True,
            trace_id="run_profile_selector",
            actor=context.get("user"),
            payload={
                "root_key": root_key,
                "dovi_profile": probe.get("dovi_profile"),
                "probe_scope": probe.get("probe_scope"),
                "video_resolution": f"{probe.get('width', 0)}x{probe.get('height', 0)}",
            },
        ),
    )

    # SUB-TYPE RESOLUTION
    # Polls category registries to retrieve available sub-types for the detected master root.
    available_subtypes = resolve_subtypes(config, root_key)

    # SUB-TYPE VALIDATION & FALLBACK
    # Emits a warning and returns a default fallback mapping if no sub-types are available.
    if not available_subtypes:
        report_status(
            state="warn",
            message=f"Category resolution failed: No available sub-types found for root key {root_key!r}.",
            context=LogContext(
                component="core.shared.run_profile_selector",
                log_path=log_path,
                silent=False,
                trace_id="run_profile_selector",
                actor=context.get("user"),
                payload={
                    "error_type": "SubtypesNotFound",
                    "root_key": root_key,
                    "available_subtypes_count": 0,
                },
            ),
        )
        return {"category": root_key, "profile": ""}

    # PROFILE SELECTION PROMPT
    # Prompts the user to select an appropriate profile from the available sub-types.
    selected_profile = prompt_profile_selection(
        root_key=root_key,
        available_subtypes=available_subtypes,
    )

    # STATUS REPORTING: SELECTION RESOLUTION SUCCESS
    # Reports the successful completion and profile selection resolution.
    report_status(
        state="done",
        message=f"Profile selection finalized: Category {root_key!r} mapped to profile {selected_profile!r}.",
        context=LogContext(
            component="core.shared.run_profile_selector",
            log_path=log_path,
            silent=True,
            trace_id="run_profile_selector",
            actor=context.get("user"),
            payload={
                "root_key": root_key,
                "selected_profile": selected_profile,
                "available_subtypes_count": len(available_subtypes),
                "available_subtypes": available_subtypes,
            },
        ),
    )

    return {"category": root_key, "profile": selected_profile}
