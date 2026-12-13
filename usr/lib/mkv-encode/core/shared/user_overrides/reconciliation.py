from typing import Any


# SYSTEM UTILITIES SUBSYSTEM: OVERRIDE RECONCILIATION & PARENT MAPPING
# This utility reconciles user overrides with base layer configuration hierarchies by performing
# surgical parent mapping and falling back to top-level injection for unmapped keys.
# [>] EXECUTING OVERRIDE RECONCILIATION
def reconcile_overrides(
    user_overrides: dict[str, Any], base_layer: dict[str, Any]
) -> dict[str, Any]:
    """
    Reconciles user overrides with base configuration layers by mapping keys to their respective parents.

    Args:
        user_overrides (dict[str, Any]): A dictionary containing user-specified configuration overrides.
        base_layer (dict[str, Any]): The base layer dictionary containing hierarchical sub-dictionaries.

    Returns:
        dict[str, Any]: A nested payload dictionary with overrides correctly mapped to parent keys or injected at the top level.
    """
    # NESTED PAYLOAD CONTAINER INITIALIZATION
    # Initializes the dictionary container to hold the reconciled and structured override payload.
    nested_payload: dict[str, Any] = {}

    # STRUCTURAL RECONCILIATION & SURGICAL PARENT MAPPING
    # Iterates through user overrides, searching for matching keys within base layer sub-dictionaries.
    for key, value in user_overrides.items():
        parent_resolved: bool = False
        for parent_key, sub_dict in base_layer.items():
            if isinstance(sub_dict, dict) and key in sub_dict:
                # RE-INSERTION GATE & PARENT MAPPING
                # Safely maps the override key and value into its corresponding parent dictionary.
                nested_payload.setdefault(parent_key, {})[key] = value
                parent_resolved = True
                break

        # FALLBACK PROTOCOL & TOP-LEVEL INJECTION
        # Inject unmapped override keys directly at the top level of the payload if no parent was resolved.
        if not parent_resolved:
            nested_payload[key] = value

    # RECONCILED PAYLOAD RETURN
    # Returns the fully reconciled and structured nested payload dictionary.
    return nested_payload
