from typing import Any

from .constants import (
    collect_dynamic_inputs,  # type: ignore[import-not-found]
    series_config,  # type: ignore[import-not-found]
    base_config,  # type: ignore[import-not-found]
    filter_schema_by_keys,  # type: ignore[import-not-found]
)


# SYSTEM UTILITIES SUBSYSTEM: SERIES POLICY EXECUTION & DYNAMIC INPUT COLLECTION
# This utility orchestrates the execution of series-level policies by sequentially collecting
# dynamic inputs for identity branching and seasonal cour parameters without banner displays.
# [>] EXECUTING SERIES POLICIES
def execute_series_policies(source: dict[str, Any]) -> None:
    """
    Executes series-level policies by sequentially gathering dynamic inputs for identity branching and seasonal cours.

    Args:
        source (dict[str, Any]): The primary data dictionary being updated during policy execution.

    Returns:
        None
    """
    # IDENTITY BRANCHING INPUT COLLECTION
    # Collects dynamic inputs for identity branching based on the series configuration policy.
    collect_dynamic_inputs(
        master_dict=source,
        policy_sequence=series_config.IDENTITY_BRANCHING_POLICY,
        critical=True,
        display_banner=False,
    )

    # SEASONAL COUR INPUT COLLECTION
    # Collects dynamic inputs for seasonal cours and structuring based on the series configuration policy.
    collect_dynamic_inputs(
        master_dict=source,
        policy_sequence=series_config.SEASONAL_COUR_POLICY,
        critical=True,
        display_banner=False,
    )


# SYSTEM UTILITIES SUBSYSTEM: IDENTITY COLLECTION POLICY EXECUTION
# This utility orchestrates identity collection policies by gathering dynamic inputs
# into the primary data dictionary based on standard configuration policies.
# [>] EXECUTING IDENTITY COLLECTION POLICY
def execute_identity_collection_policy(source: dict[str, Any]) -> None:
    """
    Executes identity collection policies by gathering dynamic inputs based on standard configuration policies.

    Args:
        source (dict[str, Any]): The primary data dictionary being populated during identity collection.

    Returns:
        None
    """
    # DYNAMIC INPUT COLLECTION: IDENTITY POLICY
    # Collects dynamic inputs into the current data dictionary using the standard identity collection policy sequence.
    collect_dynamic_inputs(
        master_dict=source,
        policy_sequence=base_config.IDENTITY_COLLECTION_POLICY,
        filter_func=filter_schema_by_keys,
    )


# SYSTEM UTILITIES SUBSYSTEM: EPISODIC POLICY EXECUTION & STRUCTURE GATHERING
# This utility orchestrates episodic policies by sequentially collecting dynamic inputs
# for episode structuring and seasonal sub-type classification within encode datasets.
# [>] EXECUTING EPISODIC POLICIES
def execute_episodic_policies(task: dict[str, Any]) -> None:
    """
    Executes episodic policies by gathering dynamic inputs for episode structures and seasonal sub-types.

    Args:
        task (dict[str, Any]): The encode data dictionary being updated during episodic policy execution.

    Returns:
        None
    """
    # EPISODE STRUCTURE INPUT COLLECTION
    # Collects dynamic inputs for episode numbering, structuring, and sequence alignment.
    collect_dynamic_inputs(
        master_dict=task,
        policy_sequence=series_config.EPISODE_STRUCTURE_POLICY,
    )

    # SEASONAL SUB-TYPE INPUT COLLECTION
    # Collects dynamic inputs for seasonal sub-type classification based on series configuration rules.
    collect_dynamic_inputs(
        master_dict=task, policy_sequence=series_config.SEASONAL_SUB_TYPE_POLICY
    )
