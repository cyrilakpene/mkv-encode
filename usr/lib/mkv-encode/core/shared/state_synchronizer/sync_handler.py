from typing import Any, cast

from .constants import (
    report_status,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    user_input,  # type: ignore[import-not-found]
    synchronize_schema_by_rules,  # type: ignore[import-not-found]
    fetch_filtered,  # type: ignore[import-not-found]
    base_config,  # type: ignore[import-not-found]
)


# SYSTEM UTILITIES SUBSYSTEM: FIELD SCHEMA METADATA RESOLUTION
# Retrieves master field configuration definitions from collection schemas and dynamically binds
# available categorical choices from external mapping dictionaries, supporting an unlimited scope of fields.
# [>] EXECUTING MASTER FIELD SCHEMA RESOLUTION
def _get_master_field_schema(
    field_key: str,
    collection_schema: list[dict[str, Any]],
    choices_map: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Searches the provided collection schema for master field definitions
    and dynamically binds associated choices from an external choices mapping dictionary.

    Args:
        field_key (str): The target data field key (e.g., 'source', 'format', 'master_type').
        collection_schema (list[dict[str, Any]]): The master schema list defining identity fields.
        choices_map (dict[str, Any] | None): Optional mapping of field keys to their corresponding choice collections.

    Returns:
        dict[str, Any]: The corresponding field configuration schema dictionary, or an empty dict if unfound.
    """
    # MASTER SCHEMA ITERATION: SEARCHING PROVIDED COLLECTION SCHEMA
    # Iterates through collection schema definitions to locate the matching field key.
    for field_def in collection_schema:
        # KEY MATCHING AUDIT: EVALUATING FIELD IDENTITY
        # Checks if the current schema definition key matches the target field key.
        if field_def.get("key") == field_key:
            # SCHEMA CLONING & IMMUTABILITY ENFORCEMENT: PRESERVING ORIGINAL STATE
            # Creates a shallow copy of the field definition dictionary to prevent mutating the global master schema.
            resolved_schema = dict(field_def)

            # DYNAMIC CHOICE BINDING & INJECTION: EXTENDING METADATA
            # Verifies that a choice mapping dictionary is provided and contains valid entries for the target field key.
            if choices_map:
                choice_values = choices_map.get(field_key)
                if isinstance(choice_values, list):
                    # CATEGORICAL ASSIGNMENT: BINDING CHOICE ARRAY
                    # Injects the dynamic choice collection directly into the resolved field schema copy.
                    resolved_schema["choices"] = choice_values

            # ATOMIC EMISSION: RESOLVED FIELD SCHEMA RETURN
            # Returns the fully reconciled field configuration schema dictionary.
            return resolved_schema

    # UNFOUND FIELD FALLBACK: TERMINATING WITH EMPTY SCHEMA
    # Returns an empty dictionary if the requested field key has no corresponding definition in the collection schema.
    return {}


# SYSTEM UTILITIES SUBSYSTEM: DATABASE SYNCHRONIZATION & STATE ORCHESTRATION
# This utility coordinates interactive field editing during database synchronization,
# leveraging the user_input ingestion subsystem to prompt for field names and target values,
# validate type casting, and track modification states.
# [>] EXECUTING PROMPT AND EDIT FIELDS
def prompt_and_edit_fields(
    source: dict[str, Any], resolved_view: dict[str, str] | None = None
) -> tuple[dict[str, Any], bool]:
    """
    Interactively prompts the user to select and edit fields from the source data,
    leveraging user_input() for both field selection and value editing.
    Pressing Enter with empty input exits the loop.

    Args:
        source (dict[str, Any]): The source data dictionary being synchronized.
        resolved_view (dict[str, str] | None): Optional mapping of view display names to source data keys.

    Returns:
        tuple[dict[str, Any], bool]: The updated source dictionary and a boolean mutation flag.
    """
    modified = False

    # VIEW MAPPING INITIALIZATION: BUILDING BIDIRECTIONAL LOOKUPS
    # Maps display names (e.g., "Master Type") to flat source keys (e.g., "master_type") and vice-versa.
    display_to_key: dict[str, str] = {}
    key_to_display: dict[str, str] = {}

    if resolved_view:
        for display_name, path in resolved_view.items():
            flat_key = path.split(".")[-1]
            display_to_key[display_name] = flat_key
            display_to_key[display_name.lower()] = flat_key
            display_to_key[flat_key] = flat_key
            key_to_display[flat_key] = display_name

    # CHOICES REGISTRY MAPPING: BINDING MASTER CONFIGURATION SCHEMAS
    # Defines external mapping of field keys to their respective master choice lists from BaseConfig.
    choices_registry = {
        "source": getattr(base_config, "VIDEO_SOURCE_SCHEMA", None),
        "format": getattr(base_config, "MEDIA_FORMAT_SCHEMA", None),
        "master_type": getattr(base_config, "MEDIA_ORIGIN_SCHEMA", None),
        "media_type": getattr(base_config, "CATEGORY_TYPE_SCHEMA", None),
    }

    # INTERACTIVE EDIT LOOP INITIATION
    # Loops continuously to accept field names for editing until an empty string input is received.
    while True:
        # DATA DISTILLATION: FILTERING EXCLUDED FIELDS
        # Utilizes fetch_filtered to exclude internal or system keys (like 'media_type') from editing options.
        filtered_source = fetch_filtered(
            path="",
            source=source,
            patterns=["media_type"],
            target_keys=[],
        )

        # CHOICE MAPPING: MERGING SOURCE AND VIEW-SCHEMA KEYS
        # Includes schema-backed fields even when synchronization omitted their empty values.
        editable_keys = dict.fromkeys([*filtered_source.keys(), *key_to_display.keys()])
        editable_keys.pop("media_type", None)
        choices: list[str] = []
        for raw_key in editable_keys:
            display_name = key_to_display.get(raw_key, raw_key)
            choices.append(display_name or raw_key)
        choices.append("")  # Empty choice to exit

        # FIELD SELECTION SCHEMA STAGING
        # Constructs a dynamic schema definition restricting choices to filtered source keys plus empty exit,
        # using critical=True to enforce user_input's boundary checking and retry loop on typos.
        field_selection_schema: list[dict[str, Any]] = [
            {
                "key": "field_selection",
                "label": "Enter field name to edit (or press Enter to continue)",
                "cast": "str",
                "choices": choices,
                "default": "",
            }
        ]

        # INGRESS EXECUTION: FIELD NAME ACQUISITION
        # Invokes user_input to capture, sanitize, and validate the target field name selection.
        selection_result = user_input(
            field_selection_schema, silent=True, critical=True
        )

        selected_display = selection_result.get("field_selection", "").strip()

        # GUARD CLAUSE: EMPTY INPUT EXIT
        # Breaks the interactive loop immediately if the user presses Enter without typing a field name.
        if not selected_display:
            break

        # KEY RESOLUTION: MAPPING DISPLAY NAME TO FLAT SOURCE KEY
        # Resolves the human-readable selection back to its underlying flat dictionary key.
        field_key = (
            display_to_key.get(selected_display)
            or display_to_key.get(selected_display.lower())
            or selected_display
        )

        # VALUE ACQUISITION: INITIALIZE MISSING SCHEMA-BACKED FIELDS
        current_val = source.setdefault(field_key, "")

        # NESTED LIST UNWRAPPING & NORMALIZATION
        # Unwraps nested list structures (e.g., [[item1, item2]]) to prevent double bracket displays.
        while isinstance(current_val, list):
            list_items = cast(list[object], current_val)
            if len(list_items) != 1:
                break

            first_item = list_items[0]
            if not isinstance(first_item, list):
                break

            current_val = cast(list[object], first_item)

        # TYPE INFERENCE: RESOLVING CASTING TARGETS
        # Determines the current data type to map appropriate scalar or collection casting strategies.
        val_type = type(cast(Any, current_val)).__name__
        if val_type in ("int", "float", "bool", "str"):
            cast_type = val_type
        elif val_type == "list":
            list_items = cast(list[object], current_val)
            cast_type = (
                "list_int"
                if (list_items and all(isinstance(x, int) for x in list_items))
                else "list_str"
            )
        elif val_type == "tuple":
            tuple_items = cast(tuple[object, ...], current_val)
            cast_type = (
                "tuple_int"
                if (tuple_items and all(isinstance(x, int) for x in tuple_items))
                else "tuple_str"
            )
        else:
            cast_type = "str"

        # MASTER SCHEMA RESOLUTION: RETRIEVING BASECONFIG METADATA
        # Fetches master field definition from BaseConfig IDENTITY_COLLECTION_SCHEMA using the generic helper.
        master_def = _get_master_field_schema(
            field_key=field_key,
            collection_schema=getattr(base_config, "IDENTITY_COLLECTION_SCHEMA", []),
            choices_map=choices_registry,
        )

        # VALUE FORMATTING: CONVERTING LIST/TUPLE SEQUENCES TO COMMA-SEPARATED STRINGS
        # Formats sequences as clean comma-separated tokens (e.g., "John, Esther") instead of bracketed notation.
        if isinstance(current_val, (list, tuple)):
            sequence_val = cast(Any, current_val)
            display_val = ", ".join(str(item).strip("'\"") for item in sequence_val)
            field_default = display_val
        else:
            display_val = str(current_val)
            field_default = current_val

        # VALUE COLLECTION SCHEMA STAGING & MASTER CONFIG INHERITANCE
        # Constructs a dynamic schema to capture the new value, merging master configuration metadata (e.g., input='select').
        field_value_schema: list[dict[str, Any]] = [
            {
                **master_def,  # Inherits input type, choices, and column layout rules from BaseConfig
                "key": field_key,
                "label": f"Edit '{selected_display}' [{display_val}]",
                "cast": cast_type if "cast" not in master_def else master_def["cast"],
                "default": field_default,
                "allow_other": True,
            }
        ]

        # INGRESS EXECUTION: NEW VALUE ACQUISITION
        # Invokes user_input to validate, cast, and boundary-check the new field value.
        value_result = user_input(field_value_schema, silent=True, critical=False)

        # VALIDATION AUDIT: MUTATION CHECK
        # Verifies that the field was successfully registered.
        if field_key in value_result:
            new_val: Any = value_result[field_key]

            # BLANK OR UNCHANGED CUSTOM VALUE SAFEGUARD
            # If the user leaves the input blank, or submits "Other" without a new custom string
            # while the database already holds a custom value, retain the existing stored value.
            if not new_val or (
                isinstance(new_val, str)
                and new_val.lower() == "other"
                and current_val not in master_def.get("choices", [])
            ):
                new_val = current_val  # pyright: ignore[reportUnknownVariableType]

            # QUOTE SANITIZATION: STRIPPING ACCIDENTAL QUOTES FROM PARSED ITEMS
            if isinstance(new_val, list):
                new_val = [str(item).strip("'\"") for item in cast(list[Any], new_val)]
            elif isinstance(new_val, tuple):
                new_val = tuple(
                    str(item).strip("'\"") for item in cast(tuple[Any, ...], new_val)
                )

            if isinstance(current_val, list):
                current_val_cleaned = [
                    str(item).strip("'\"") for item in cast(list[Any], current_val)
                ]
            elif isinstance(current_val, tuple):
                current_val_cleaned = tuple(
                    str(item).strip("'\"")
                    for item in cast(tuple[Any, ...], current_val)
                )
            else:
                current_val_cleaned = current_val

            # STATE COMMITMENT: UPDATE EVALUATION
            # Updates the source dictionary and flags modification if the new value differs.
            if new_val != current_val_cleaned:
                source[field_key] = new_val
                modified = True
                report_status(
                    state="info",
                    message=f"Updated {selected_display!r} -> {new_val}",
                    context=LogContext(
                        component="core.shared.sync_state_with_database",
                        log_path=log_path,
                        silent=True,
                        trace_id="sync_state_with_database",
                        actor=context.get("user"),
                        payload={"field_key": field_key, "new_val": str(new_val)},
                    ),
                )
            else:
                report_status(
                    state="info",
                    message=f"No change detected for {selected_display!r}.",
                    context=LogContext(
                        component="core.shared.sync_state_with_database",
                        log_path=log_path,
                        silent=False,
                        trace_id="sync_state_with_database",
                        actor=context.get("user"),
                        payload={"field_key": field_key},
                    ),
                )

    # STATE RETURN: FINALIZED SOURCE & MODIFICATION FLAG
    # Returns the updated source dictionary along with the boolean mutation tracking flag.
    return source, modified


# SYSTEM UTILITIES SUBSYSTEM: DATABASE SYNCHRONIZATION & STATE ORCHESTRATION
# This utility coordinates database synchronization state, schema rule hydration, requirement baselines,
# and dual-gate mutation evaluation for pipeline continuity.
# [>] EXECUTING DATABASE SYNCHRONIZATION HANDLER
def handle_database_sync(
    source: dict[str, Any],
    existing_data: dict[str, Any],
    mapping: dict[str, Any],
    manifest: dict[str, Any],
    resolved_view: dict[str, str] | None = None,
) -> tuple[dict[str, Any], bool]:
    """
    Coordinates database synchronization state, schema rule hydration, requirement baselines,
    and dual-gate mutation evaluation for pipeline continuity.

    Args:
        state (dict[str, Any]): The primary state dictionary containing master data, identity records, and manifests.

    Returns:
        tuple[dict[str, Any], bool]: A tuple containing the updated master dictionary and a boolean indicating if changes were made.
    """

    # SCHEMA HYDRATION: SYNCHRONIZING ATTRIBUTE MAPPING
    # Synchronizes schema mapping rules against existing identity records and master data.
    synced_data, is_populated, is_modified = synchronize_schema_by_rules(
        master_dict=source,
        existing_data=existing_data,
        mapping=mapping,
    )
    # REGISTRY HYDRATION: COMMITTING DATABASE DATA TO SESSION
    # Updates the master dictionary with synchronized data if population or modification occurred.
    if is_populated or is_modified:
        source.update(synced_data)

    # INTERACTIVE FIELD EDITING: PROMPTING AND UPDATING SELECTED VALUES
    # Prompts the user interactively to select and modify specific field values using user_input().
    source, values_edited = prompt_and_edit_fields(source, resolved_view=resolved_view)

    # STABILITY AUDIT: RESOLVING MULTI-TIERED REQUIREMENT BASELINES
    # Extends requirements baseline from common manifest entries.
    requirements = list(manifest.get("COMMON", []))

    # PRIMARY CATEGORY AUDIT
    # Resolves media type and extends requirements with category-specific rules.
    media_type = source.get("media_type", "unknown")
    requirements.extend(manifest.get("CATEGORIES", {}).get(media_type, []))

    # SUB-CATEGORY DRILL-DOWN
    # Normalizes sub-types and extends requirements with sub-category specific rules.
    sub_val: str | list[str] = manifest.get("sub_type") or []
    sub_types = [sub_val] if isinstance(sub_val, str) else sub_val

    for sub in sub_types:
        requirements.extend(manifest.get("SUB_CATEGORIES", {}).get(sub, []))

    # INTEGRITY AUDIT: SELECTIVE HOLLOW RECORD DETECTION
    # Checks for incomplete records across non-optional requirements.
    _is_incomplete = any(not source.get(k) for k in requirements)

    # COMMIT LOGIC: DUAL-GATE VALIDATION
    # Evaluates mutation flags combining structural modification and manual edits.
    has_changed = is_modified or values_edited

    # DATA CONTINUITY: PERSISTING THE RESOLVED SIGNATURE
    # Returns the updated master dictionary, mutation flag, and job identifier.
    return source, has_changed
