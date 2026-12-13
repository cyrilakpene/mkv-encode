from typing import Any

from .constants import (
    LogContext,  # type: ignore[import-not-found]
    base_config,  # type: ignore[import-not-found]
    collect_dynamic_inputs,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    report_status,  # type: ignore[import-not-found]
)


# PIPELINE ORCHESTRATION SUBSYSTEM: INTERACTIVE FALLBACK HANDLER
# This utility manages the interactive execution path when no explicit CLI arguments are provided,
# initializing logging status reports, default registries, and dynamic input collection policies.
# [>] EXECUTING INTERACTIVE PIPELINE FALLBACK
def interactive_fallback(_args: Any) -> None:
    """
    Handler executed when no CLI arguments are passed (original interactive behavior).

    Args:
        _args (Any): Parsed argparse Namespace object containing raw or empty command line flags.

    Returns:
        None: Executes pipeline setup and dynamic input collection routines in-place.
    """
    # STATUS REPORTING: INITIALIZATION LOG
    # Reports an informational status message to the audit logs, marking the start of the MKV-encode orchestrator.
    report_status(
        state="info",
        message="INITIALIZING THE MKV-ENCODE ORCHESTRATOR",
        context=LogContext(
            component="core.pipeline.run_pipeline",
            log_path=log_path,
            trace_id="run_pipeline",
            actor=context.get("user"),
        ),
    )

    # REGISTRY INITIALIZATION: GLOBAL STATE SETUP
    # Instantiates or resets the default global registry container.
    _, DEFAULT_GLOBAL_REGISTRY = create_global_registry()

    # SOURCE DICTIONARY VALIDATION & STAGING
    # Ensures the source key exists within the global registry dictionary, initializing an empty sub-dictionary if missing.
    if "source" not in DEFAULT_GLOBAL_REGISTRY:
        DEFAULT_GLOBAL_REGISTRY["source"] = {}

    source = DEFAULT_GLOBAL_REGISTRY["source"]

    # DYNAMIC INGRESS EXECUTION: POLICY COLLECTION
    # Triggers interactive dynamic input collection against the source dictionary using the base configuration policy sequence.
    collect_dynamic_inputs(
        master_dict=source,
        policy_sequence=base_config.CATEGORY_SELECTOR_POLICY,
        critical=True,
    )
