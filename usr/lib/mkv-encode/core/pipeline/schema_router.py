from .constants import (
    DEFAULT_GLOBAL_REGISTRY,  # type: ignore[import-not-found]
    LogContext,  # type: ignore[import-not-found]
    getting_series_inputs,  # type: ignore[import-not-found]
    context,  # type: ignore[import-not-found]
    log_path,  # type: ignore[import-not-found]
    report_status,  # type: ignore[import-not-found]
)


# PIPELINE ORCHESTRATION SUBSYSTEM: MEDIA SCHEMA PROCESSOR & WORKFLOW ROUTER
# This utility inspects the media schema from the global registry, logs workflow branching states,
# and routes execution to appropriate series or movie handlers.
# [>] EXECUTING MEDIA SCHEMA PROCESSING & ROUTING
def process_media_schema() -> str:
    """
    Processes media schemas by extracting media types from the global registry and branching to appropriate workflow handlers.

    Returns:
        str: Detected media type classification.
    """
    # SOURCE & MEDIA TYPE EXTRACTION
    # Retrieves the source configuration dictionary from the global registry and extracts the media type attribute.
    source = DEFAULT_GLOBAL_REGISTRY.get("source", {})
    media_type = source.get("media_type", "")

    # STATUS REPORTING: SCHEMA BRANCHING AUDIT
    # Logs an informational status entry detailing the detected media type and payload context.
    report_status(
        state="item",
        message=f"Schema branching: Detected media_type={media_type!r}",
        context=LogContext(
            component="core.pipeline.run_pipeline",
            log_path=log_path,
            silent=True,
            trace_id="run_pipeline",
            actor=context.get("user"),
            payload={"source": source, "media_type": media_type},
        ),
    )

    # WORKFLOW ROUTING & CONDITIONAL DISPATCH
    # Evaluates the media type classification and dispatches execution to corresponding workflow handlers,
    # raising NotImplementedError for unhandled or unsupported formats.
    if media_type in ["series", "mini-series"]:
        getting_series_inputs()
    elif media_type == "movie":
        raise NotImplementedError
    else:
        raise NotImplementedError

    # MEDIA TYPE RETURN
    # Returns the successfully evaluated and processed media type string.
    return media_type
