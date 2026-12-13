from typing import Any

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: URI POINTER RESOLUTION & COLLISION HANDLING
# This utility resolves period-delimited URI pointer paths within registry dictionaries,
# handling missing root namespaces, dynamic container initialization, and structural collisions.
# [>] EXECUTING URI POINTER RESOLUTION
def resolve_uri_pointer(registry: dict[str, Any], uri: str) -> dict[str, Any]:
    """
    Resolves a period-delimited URI pointer path within a registry, auto-creating missing containers
    and gracefully resolving type collisions.

    Args:
        registry (dict[str, Any]): The primary registry dictionary to traverse.
        uri (str): The period-delimited URI pointer string representing the hierarchical path.

    Returns:
        dict[str, Any]: The terminal container dictionary reference pointed to by the URI.

    Raises:
        KeyError: If the root namespace of the URI is not registered.
    """
    # PATH SPLITTING & ROOT EXTRACTION
    # Splits the URI string into components and extracts the root namespace key.
    path_parts = uri.split(".")
    root_key = path_parts[0]

    # ROOT NAMESPACE VALIDATION
    # Raises a KeyError if the root namespace is absent from the registry.
    if root_key not in registry:
        raise KeyError(f"Root namespace {root_key!r} is not registered.")

    # POINTER INITIALIZATION
    # Initializes the traversal pointer to the root registry node.
    ptr = registry[root_key]

    # PATH TRAVERSAL & CONTAINER RESOLUTION
    # Iterates through subsequent path components, handling collisions and initializing missing nodes.
    for part in path_parts[1:]:
        # STRUCTURAL COLLISION RESOLUTION
        # Converts non-dictionary nodes into legacy container dictionaries if a collision occurs.
        if part in ptr and not isinstance(ptr[part], dict):
            collision_value = ptr.pop(part)
            ptr[part] = {"__legacy_collision__": collision_value}
            report_status(
                state="warn",
                message=f"Structural collision resolved: Non-dictionary node {part!r} converted to container wrapper.",
                context=LogContext(
                    component="core.create.metadata",
                    log_path=log_path,
                    silent=True,
                    trace_id="metadata",
                    actor=context.get("user"),
                    payload={"uri": uri, "collision_part": part, "root_key": root_key},
                ),
            )
        # MISSING NODE INITIALIZATION
        # Initializes an empty dictionary container if the part is not yet present in the pointer.
        elif part not in ptr:
            ptr[part] = {}

        # POINTER ADVANCEMENT
        # Advances the traversal pointer to the next nested container level.
        ptr = ptr[part]

    # TERMINAL POINTER RETURN
    # Returns the fully resolved terminal dictionary pointer.
    return ptr
