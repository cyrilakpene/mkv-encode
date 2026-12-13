from typing import Any

from .discovery import discover_tunable_parameters  # type: ignore[import-not-found]
from .schema_builder import build_ingress_schema  # type: ignore[import-not-found]
from .reconciliation import reconcile_overrides  # type: ignore[import-not-found]
from .constants import (
    report_status,  # type: ignore[import-not-found]
    user_input,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    MenuConfig,  # type: ignore[import-not-found]
    UIConfig,  # type: ignore[import-not-found]
    create_global_registry,  # type: ignore[import-not-found]
    DEFAULT_GLOBAL_REGISTRY,  # type: ignore[import-not-found]
)


# USER OVERRIDES SUBSYSTEM: CONFIGURATION OVERRIDE HARVESTING & APPLICATION
# This utility discovers tunable parameters from user profiles, orchestrates interactive UI menus
# for parameter selection, gathers operator overrides, reconciles nested structures, and synchronizes the global registry.
# [>] EXECUTING USER OVERRIDES APPLICATION
def apply_user_overrides(registry: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
    """
    Discovers tunable parameters, prompts the user for overrides via an interactive menu,
    and applies the synchronized updates to the master and global registries.

    Args:
        registry (dict[str, Any]): The master state registry containing profile configurations.
        **kwargs (Any): Additional keyword arguments for configuration overrides.

    Returns:
        dict[str, Any]: The master registry dictionary reference.
    """
    # GLOBAL REGISTRY & PROFILE EXTRACTION
    # Retrieves the global registry singleton reference and extracts the profile dictionary from the master registry.
    global_registry = DEFAULT_GLOBAL_REGISTRY
    profile: dict[str, Any] = registry.get("profile", {})

    # PARAMETER DISCOVERY & HARVESTING
    # Discovers and harvests base layers and tunable parameters from the profile configuration.
    base_layer, tunable_params = discover_tunable_parameters(profile)

    # UI SYNTHESIS: MAPPING TUNABLE VECTORS
    # Creates a mapping dictionary of override options for each discovered tunable parameter key.
    override_options = {key: (lambda k=key: k) for key in tunable_params.keys()}

    # SELECTION GATE: DYNAMIC INGRESS VIA MENU CONFIG
    # Instantiates a menu configuration to present discovered tunable parameters to the user in an interactive UI.
    menu_cfg = MenuConfig(
        options=override_options,
        title="DISCOVERED TUNABLE PARAMETERS (ACTIVE SESSION)",
        state=tunable_params,
        critical=False,
        shorthand=True,
        batch=True,
        ui_config=UIConfig(
            cols=2,
            id_type="mnemonic",
            row_template="{key:<12} | Current: {val:<12}",
        ),
    )

    selected_keys = menu_cfg.execute()

    # TERMINATION GUARD: NULL-INTERVENTION
    # Returns the master registry early if no parameter keys were selected by the user.
    if not selected_keys:
        return registry

    if isinstance(selected_keys, str):
        selected_keys = [selected_keys]

    # DYNAMIC INGRESS SCHEMA SYNTHESIS
    # Synthesizes an ingress schema based on the selected keys and tunable parameters.
    ingress_schema = build_ingress_schema(selected_keys, tunable_params)

    # INGRESS RESOLUTION: GATHERING OPERATOR OVERRIDES
    # Prompts for and gathers user input overrides based on the synthesized ingress schema.
    user_overrides: dict[str, Any] = user_input(
        schema=ingress_schema, critical=True, silent=True
    )

    # STRUCTURAL RECONCILIATION
    # Reconciles the gathered user overrides with the base configuration layer structure.
    nested_payload = reconcile_overrides(user_overrides, base_layer)

    # GLOBAL REGISTRY POPULATION: TARGETING PROFILE NAMESPACE
    # Updates the global registry under the profile namespace with the reconciled override payload.
    success, global_registry = create_global_registry(
        registry=global_registry,
        category="profile",
        user=nested_payload,
    )

    # RESOLUTION AUDIT: FINAL TELEMETRY SYNC
    # Reports a success status audit telemetry sync if global registry population succeeds.
    if success:
        report_status(
            state="done",
            message=f"Configuration override synchronization successful: Synchronized {len(user_overrides)} active parameters.",
            context=LogContext(
                component="core.shared.apply_user_overrides",
                log_path=log_path,
                silent=True,
                trace_id="apply_user_overrides",
                actor=context.get("user"),
                payload={
                    "keys": list(user_overrides.keys()),
                },
            ),
        )

    # MASTER REGISTRY RETURN
    # Returns the master registry dictionary reference.
    return registry
