from typing import Any

from .constants import base_config  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: INGRESS SCHEMA CONSTRUCTION & TYPE RESOLUTION
# This utility builds ingress schemas from selected keys and tunable parameters by resolving types,
# configuring cast targets, label hints, and integrating industrial encoder constraints.
# [>] EXECUTING INGRESS SCHEMA BUILDER
def build_ingress_schema(
    selected_keys: list[str], tunable_params: dict[str, Any]
) -> list[dict[str, Any]]:
    """
    Builds an ingress schema list from selected keys and tunable parameters with type-safe cast targets and constraints.

    Args:
        selected_keys (list[str]): A list of selected parameter keys to include.
        tunable_params (dict[str, Any]): A dictionary mapping parameter keys to their current values.

    Returns:
        list[dict[str, Any]]: A list of field specification dictionaries representing the ingress schema.
    """
    # INGRESS SCHEMA CONTAINER INITIALIZATION
    # Initializes the list container to hold the constructed ingress field specifications.
    ingress_schema: list[dict[str, Any]] = []

    # KEY SANITIZATION & ITERATION
    # Iterates through cleaned and stripped keys derived from the selected keys list.
    for k in [s.strip(" []:()") for s in selected_keys]:
        if k in tunable_params:
            current_val: Any = tunable_params[k]
            cast_target: str = "str"
            label_hint: str = ""
            float_keys: list[str] = ["crf"]

            # LOGIC GATE & TYPE RESOLUTION FIREWALL
            # Resolves cast targets and label hints based on the data type and key name of the current value.
            if isinstance(current_val, list):
                cast_target = (
                    "list_int"
                    if (current_val and isinstance(current_val[0], int))
                    else "list_str"
                )
                label_hint = "(comma-separated)"
            elif k in float_keys or isinstance(current_val, float):
                cast_target = "float"
            elif isinstance(current_val, int) and not isinstance(current_val, bool):
                cast_target = "int"

            # FIELD SPECIFICATION & INGRESS NODE CONSTRUCTION
            # Constructs the baseline dictionary defining the field specification attributes.
            field_spec: dict[str, Any] = {
                "key": k,
                "label": f"Set {k} {label_hint}",
                "cast": cast_target,
                "default": current_val,
            }

            # ENFORCEMENT INTEGRATION & INDUSTRIAL CONSTRAINTS
            # Updates the field specification with encoder constraints if defined in base_config.
            if k in base_config.ENCODER_CONSTRAINTS:
                field_spec.update(base_config.ENCODER_CONSTRAINTS[k])

            ingress_schema.append(field_spec)

    # INGRESS SCHEMA RETURN
    # Returns the fully constructed and constraint-enriched ingress schema list.
    return ingress_schema
