from typing import Any, Callable

from .guard import check_mutation_guard  # type: ignore[import-not-found]
from .synthesizer import synthesize_payload  # type: ignore[import-not-found]
from .persistence import commit_to_persistence  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: SESSION DATABASE PERSISTENCE & SYNTHESIS ORCHESTRATION
# This utility coordinates mutation guarding, payload synthesis, and persistence commitments
# to safely synchronize session records and schemas to database storage.
# [>] EXECUTING SESSION DATABASE PERSISTENCE
def save_session_to_database(
    sources: dict[str, dict[str, Any]],
    database_path: str,
    mapping_registry: dict[str, Any],
    synthesis_engine: Callable[..., dict[str, Any]],
    signatures: dict[str, str],
    has_changed: bool = True,
    unit_configs: list[dict[str, list[str] | str]] | None = None,
) -> None:
    """
    Coordinates mutation guarding, data synthesis, terminal status reporting, and persistence commits.

    Args:
        sources (dict[str, dict[str, Any]]): Dictionary of multi-source data buffers mapped by identifier.
        database_path (str): The hierarchical database URI path or filesystem destination.
        mapping_registry (dict[str, Any]): The central mapping registry dictionary for payload alignment.
        synthesis_engine (Callable[..., dict[str, Any]]): The injected engine function responsible for payload generation.
        signatures (dict[str, str]): Dictionary of structural or cryptographic signatures.
        has_changed (bool): Flag indicating whether record state has mutated, determining if persistence is required.
        unit_configs (list[dict[str, list[str] | str]] | None): Optional list of unit configuration structures.

    Returns:
        None
    """
    # MUTATION GUARD EVALUATION
    # Evaluates the mutation flag to short-circuit and avoid redundant persistence cycles if records are stable.
    if not check_mutation_guard(has_changed):
        return None

    # PAYLOAD SYNTHESIS INVOCATION
    # Weaves multi-source buffers, signatures, and mappings into a schema-compliant payload via the synthesis engine.
    final_payload = synthesize_payload(
        sources=sources,
        signatures=signatures,
        mapping_registry=mapping_registry,
        synthesis_engine=synthesis_engine,
        unit_configs=unit_configs,
    )
    # print(final_payload)

    # PERSISTENCE COMMITMENT DELEGATION
    # Commits the finalized payload to storage at the target database path and manages backup rotations.
    commit_to_persistence(database_path=database_path, final_payload=final_payload)

    # TERMINATION RETURN
    # Returns None upon successful session synchronization.
    return None
