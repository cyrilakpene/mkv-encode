from typing import Any, Callable


# SYSTEM UTILITIES SUBSYSTEM: VISUAL LENS RESOLUTION & FEDERATION
# This utility resolves and traverses multi-domain visual lenses across target data structures
# and registry federations using period-delimited path segments, robust pivot signature matching,
# and integrated rendering strategies.
# [>] EXECUTING VISUAL LENS RESOLUTION & RENDERING
def resolve_visual_lens(
    target_data: dict[str, Any],
    registries: list[dict[str, Any]],
    pivot_map: dict[tuple[str, ...], str],
    render_callback: Callable[[dict[str, str], list[str], str], None] | None = None,
    buffer: list[str] | None = None,
    path: str = "",
) -> dict[str, str]:
    """
    Resolves a target visual lens address using pivot signature matching and federation registries,
    with optional integrated rendering execution.

    Args:
        target_data (dict[str, Any]): The target data dictionary used for signature validation.
                                      Supports both nested structures and flat dot-notation keys.
        registries (list[dict[str, Any]]): A list of registry dictionaries to search for the lens schema.
        pivot_map (dict[tuple[str, ...], str]): A mapping of signature tuples to dot-delimited lens addresses.
        render_callback (Optional[Callable[[dict[str, str], list[str], str], None]]): Optional renderer function
                                                                                   to invoke upon successful resolution.
        buffer (Optional[list[str]]): Target buffer for rendered outputs if a callback is provided.
        path (str): The target data path string passed to the renderer.

    Returns:
        dict[str, str]: The resolved visual lens dictionary configuration, or an empty dictionary if unfound.
    """
    # FALLBACK INITIALIZATION
    # Sets the default selected lens address from the pivot map or falls back to basic view.
    selected_address: str = pivot_map.get(("DEFAULT",), "GENERAL.BASIC_VIEW")

    # SIGNATURE PROBE: THE ATOMIC INTEGRITY CHECK
    # Iterates through pivot signatures to find high-fidelity matches against target data.
    for signature, address in pivot_map.items():
        if "DEFAULT" in signature:
            continue

        # LOGIC GATE: ROBUST MULTI-FORMAT VALIDATION
        # Confirms all signature keys are present either as exact top-level keys
        # or as prefixes within flattened dot-notation keys (e.g., 'staff' matching 'staff.director').
        if all(
            key in target_data
            or any(k == key or k.startswith(f"{key}.") for k in target_data)
            for key in signature
        ):
            selected_address = address
            break  # PRIORITY LOCK: High-fidelity match confirmed.

    resolved_schema: dict[str, str] = {}

    # REGISTRY FEDERATION: THE CROSS-DOMAIN SEARCH
    # Traverses each federation registry using period-delimited path segments from the selected address.
    for registry in registries:
        current_level: dict[str, Any] | None = registry
        path_segments: list[str] = selected_address.split(".")

        # NESTED DRILLING: RECURSIVE PATH TRAVERSAL
        # Drills down through nested dictionaries along each path segment.
        for part in path_segments:
            next_level: dict[str, Any] | None = current_level.get(part)
            if isinstance(next_level, dict):
                current_level = next_level
            else:
                current_level = None
                break

        # VALIDATION: SUCCESSFUL SCHEMA ACQUISITION
        # Captures the current dictionary level if successfully resolved.
        if current_level:
            resolved_schema = current_level
            break

    # SELF-CONTAINED RENDERING EXECUTION
    # If a render callback and buffer are provided, handle rendering directly using the resolved schema.
    if resolved_schema and render_callback and buffer is not None:
        render_callback(resolved_schema, buffer, path)

    # ATOMIC EMISSION: RESOLVED SCHEMA OR EMPTY FALLBACK
    # Returns the resolved visual lens dictionary configuration or an empty dictionary if unfound.
    return resolved_schema
