from typing import Any

from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    execute_x265_binary_direct,  # type: ignore[import-not-found]
    probe_file_vitals,  # type: ignore[import-not-found]
    ProbeScope,  # type: ignore[import-not-found]
    X265_INDUSTRIAL_METRICS,  # type: ignore[import-not-found]
    gather_industrial_telemetry,  # type: ignore[import-not-found]
)


# VIDEO ENCODING SUBSYSTEM: PRODUCTION FINALIZATION & METADATA CONSOLIDATION
# This utility executes direct binary x265 encoding, gathers industrial telemetry, performs
# post-encode forensic verification, and consolidates final metadata into the global registry.
# [>] EXECUTING PRODUCTION FINALIZATION AND CONSOLIDATION
def finalize_production_and_consolidate(
    context: dict[str, Any],
    bins: dict[str, Any],
    vf_chain: str,
    registry: dict[str, Any],
) -> tuple[bool, dict[str, Any]]:
    """
    Finalizes production encoding, gathers industrial telemetry, verifies output vitals, and consolidates registry state.

    Args:
        context (dict[str, Any]): The execution context dictionary required for encoding and verification.
        bins (dict[str, Any]): A dictionary of binary executable paths.
        vf_chain (str): The video filter chain string.
        registry (dict[str, Any]): The active global state registry dictionary.

    Returns:
        tuple[bool, dict[str, Any]]: A tuple containing a success boolean flag and the fully consolidated state registry.
    """
    # SOURCE PATH & PROFILE EXTRACTION
    # Extracts source paths, vitals, and encoding profiles from ingress data and state registries.
    vitals = registry.get("vitals", {})
    profile = registry.get("profile", {})
    source_path: str = registry.get("session", {}).get("file_path", "").strip()

    # DIRECT X265 BINARY ENCODING EXECUTION
    # Executes the direct x265 binary encoding process with configured vitals, raw profile, and filter chains.
    encode = execute_x265_binary_direct(
        context,
        source_path,
        vitals=vitals,
        raw_profile=profile,
        start_time=0,
        vf_chain=vf_chain,
    )

    # SESSION REGISTRY INTEGRATION
    # Registers encoding execution results into the session category of the global registry.
    _, registry = create_global_registry(
        category="session",
        registry=registry,
        **encode,
    )

    # ASSET IDENTIFICATION & PATH RESOLUTION
    # Extracts source, output, and log paths from the session registry.
    source_path: str = registry.get("session", {}).get("file_path", "").strip()
    output_path: str = registry.get("session", {}).get("encode_path", "").strip()
    encode_path: str = registry.get("session", {}).get("encode_log", "").strip()

    # INDUSTRIAL TELEMETRY GATHERING
    # Gathers industrial telemetry metrics from the encoding log path using the specified schema.
    telemetry = gather_industrial_telemetry(
        data_input=encode_path, schema=X265_INDUSTRIAL_METRICS
    )
    # POST-ENCODE FORENSIC VERIFICATION
    # Probes the encoded output file vitals to verify video encoding integrity.
    encode_probe = probe_file_vitals(output_path, context, bins, ProbeScope.VIDEO)

    # METADATA & TELEMETRY CONSOLIDATION
    # Consolidates gathered industrial telemetry and post-encode probe vitals into the global registry.
    _, registry = create_global_registry(
        category="metadata",
        registry=registry,
        **telemetry,
    )
    _, registry = create_global_registry(
        category="metadata.vitals",
        registry=registry,
        **encode_probe,
    )

    # PIPELINE SUCCESS REPORTING
    # Reports a completion status signaling successful pipeline execution.
    report_status(
        state="done",
        message="Production pipeline execution successfully completed.",
        context=LogContext(
            component="core.encode.start_video_encode",
            log_path=log_path,
            silent=False,
            trace_id="start_video_encode",
            actor=context.get("user"),
            payload={
                "source_path": source_path,
                "output_path": output_path,
            },
        ),
    )

    # FINAL CONSOLIDATION RETURN
    # Returns success status and the fully updated state registry.
    return True, registry
