from typing import Any, Callable


# SYSTEM UTILITIES SUBSYSTEM: PAYLOAD SYNTHESIS & ORCHESTRATION
# This utility orchestrates multi-source data buffers, cryptographic or structural signatures,
# mapping registries, and unit configurations to synthesize schema-compliant payloads via an injected engine.
# [>] EXECUTING PAYLOAD SYNTHESIS
def synthesize_payload(
    sources: dict[str, dict[str, Any]],
    signatures: dict[str, str],
    mapping_registry: dict[str, Any],
    synthesis_engine: Callable[..., dict[str, Any]],
    unit_configs: list[dict[str, list[str] | str]] | None = None,
) -> dict[str, Any]:
    """
    Passes multi-source data buffers, signatures, mapping registries, and unit
    configurations into the injected synthesis_engine function to weave schema-compliant payloads.

    Args:
        sources (dict[str, dict[str, Any]]): Dictionary of multi-source data buffers mapped by identifier.
        signatures (dict[str, str]): Dictionary of structural or cryptographic signatures.
        mapping_registry (dict[str, Any]): The central mapping registry dictionary for payload alignment.
        synthesis_engine (Callable[..., dict[str, Any]]): The injected engine function responsible for payload generation.
        unit_configs (list[dict[str, list[str] | str]] | None): Optional list of unit configuration structures.

    Returns:
        dict[str, Any]: The fully woven, schema-compliant synthesized payload dictionary.
    """
    # PAYLOAD GENERATION & SYNTHESIS INVOCATION
    # Invokes the injected synthesis engine with structured data buffers, signatures, registries, and configuration parameters.
    final_payload = synthesis_engine(
        sources=sources,
        signatures=signatures,
        mapping_registry=mapping_registry,
        strip_null=True,
        scope=".",
        unit_configs=unit_configs,
    )

    # FINAL PAYLOAD RETURN
    # Returns the successfully synthesized schema-compliant payload dictionary.
    return final_payload
