from typing import Any

from .constants import report_status, LogContext, context, log_path  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: SESSION PATH STABILIZATION & HIERARCHICAL MAPPING
# This utility inspects session registries and arguments to construct hierarchical URI pointers
# for database synchronization and identity tracking.
# [>] EXECUTING SESSION PATH STABILIZATION
def stabilize_session_paths(registry: dict[str, Any], kwargs: dict[str, Any]) -> None:
    """
    Constructs hierarchical URI pointers for database synchronization.

    Args:
        registry (dict[str, Any]): The central registry dictionary containing source and session data.
        kwargs (dict[str, Any]): Additional keyword arguments containing fallback configuration parameters.

    Returns:
        None
    """
    # REGISTRY EXTRACTION: SOURCE & SESSION
    # Retrieves source and session dictionaries from the central registry, defaulting to empty states.
    src = registry.get("source", {})
    sess = registry.get("session", {})

    # IDENTITY & ENCODE IDENTIFIER RETRIEVAL
    # Extracts identity and encode identifiers from the session metadata.
    p_id = sess.get("identity_id")
    e_id = sess.get("encode_id")

    # MEDIA TYPE RESOLUTION
    # Determines the media classification string from source metadata, kwargs, or defaults to 'unknown'.
    media_type = (
        src.get("media_type") or kwargs.get("media_type") or "unknown"
    ).lower()

    # IDENTITY PATH RESOLUTION & DATABASE PATH EVALUATION
    # Checks for valid identity identifiers free of resolution errors before constructing URI paths.
    if p_id and "id_resolution_error" not in str(p_id):
        sess["identity_path"] = f"category.{media_type}.identity.{p_id}"

        # ENCODE DATABASE PATH RESOLUTION
        # Constructs the database path if a valid encode identifier is present and logs the mapping.
        if e_id and "id_resolution_error" not in str(e_id):
            sess["database_path"] = f"encodes.{media_type}.{p_id}.{e_id}"
            report_status(
                state="item",
                message=f"Hierarchical database path successfully stabilized: {sess['database_path']}.",
                context=LogContext(
                    component="core.create.metadata",
                    log_path=log_path,
                    silent=True,
                    trace_id="metadata",
                    actor=context.get("user"),
                    payload={
                        "database_path": sess["database_path"],
                        "media_type": media_type,
                    },
                ),
            )
        else:
            # ENCODE PATH PURGING
            # Removes the database path key if the encode identifier is missing or invalid.
            sess.pop("database_path", None)
    else:
        # SESSION PATH PURGING
        # Purges both identity and database paths if the identity identifier is invalid or missing.
        sess.pop("identity_path", None)
        sess.pop("database_path", None)
