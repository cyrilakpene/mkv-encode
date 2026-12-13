from typing import Any, cast

from .strategies import get_strategy_rule  # type: ignore[import-not-found]
from .constants import report_status, LogContext, generate_job_id, context, log_path  # type: ignore[import-not-found]


# IDENTITY SUBSYSTEM: CONTEXT SYNCHRONIZATION & JOB IDENTIFIER STABILIZATION
# This utility synchronizes Parent and Encode identifiers with the current pipeline state,
# resolving naming convention templates and stabilizing unique job IDs based on source and task metadata.
# [>] EXECUTING IDENTITY CONTEXT STABILIZATION
def stabilize_identity_context(
    registry: dict[str, Any],
    rules: Any,
    category: str,
    kwargs: dict[str, Any],
) -> None:
    """
    Synchronizes Parent and Encode identifiers with the current state.

    Args:
        registry (dict[str, Any]): The central registry dictionary containing source, task, and session state.
        rules (Any): The rules module or configuration object containing naming templates.
        category (str): The operational category determining which identifiers require stabilization.
        kwargs (dict[str, Any]): Additional keyword arguments providing fallback metadata.

    Returns:
        None: Modifies the registry session in-place and reports status updates.
    """
    # SESSION CATEGORY BYPASS
    # Bypasses identity stabilization early if the operational category is strictly a session.
    if category == "session":
        return

    # REGISTRY SUBSYSTEM EXTRACTION
    # Extracts source, task, and session dictionaries from the central state registry.
    src = registry.get("source", {})
    task = registry.get("task", {})
    sess = registry.get("session", {})

    # MEDIA TYPE & PARENT IDENTIFIER RESOLUTION
    # Resolves media type with fallback options and retrieves the existing parent identity ID.
    media_type: str = src.get("media_type") or kwargs.get("media_type") or "unknown"
    p_id = sess.get("identity_id")

    # PARENT IDENTIFIER STABILIZATION
    # Stabilizes the parent identity ID using naming templates when category or missing ID dictates it.
    if category.startswith("source") or not p_id:
        # RESOLVE NAMING TEMPLATES FROM RULES (OBJECT OR DICTIONARY)
        # Retrieves templates safely whether rules is passed as a module/object or a keyword argument dictionary.
        templates = getattr(cast(object, rules), "NAMING_CONVENTION_TEMPLATES", None)
        if not templates and isinstance(rules, dict):
            rules_dict = cast(dict[str, Any], rules)
            templates = rules_dict.get("NAMING_CONVENTION_TEMPLATES")

        if templates:
            rule_key = get_strategy_rule(media_type, src)
            naming_rule = templates.get(rule_key)

            if naming_rule:
                clean_src = src.copy()
                try:
                    clean_src["season"] = int(clean_src.get("season", 0))
                except (TypeError, ValueError):
                    clean_src["season"] = 0

                p_id = generate_job_id(rule=naming_rule, data=clean_src)
                sess["identity_id"] = p_id

                report_status(
                    state="item",
                    message=f"Parent identity ID successfully stabilized: {p_id!r}.",
                    context=LogContext(
                        component="core.create.metadata",
                        log_path=log_path,
                        silent=True,
                        trace_id="metadata",
                        actor=context.get("user"),
                        payload={
                            "identity_id": p_id,
                            "media_type": media_type,
                            "category": category,
                        },
                    ),
                )

    # ENCODE IDENTIFIER RETRIEVAL
    # Retrieves the existing encode ID from the session state.
    e_id = sess.get("encode_id")

    # ENCODE IDENTIFIER STABILIZATION
    # Stabilizes the encode ID using episode templates when category or missing ID dictates it.
    if category.startswith("task") or not e_id:
        # RESOLVE NAMING TEMPLATES FROM RULES (OBJECT OR DICTIONARY)
        # Retrieves templates safely whether rules is passed as a module/object or a keyword argument dictionary.
        templates = getattr(cast(object, rules), "NAMING_CONVENTION_TEMPLATES", None)
        if not templates and isinstance(rules, dict):
            rules_dict = cast(dict[str, Any], rules)
            templates = rules_dict.get("NAMING_CONVENTION_TEMPLATES")

        if templates:
            episode_rule = templates.get("episode_title")

            if episode_rule:
                clean_task = task.copy()
                raw_ep = clean_task.get("episode")
                if raw_ep is None or raw_ep == "":
                    return

                try:
                    clean_task["episode"] = int(raw_ep)
                except (TypeError, ValueError):
                    clean_task["episode"] = 0

                full_context = {**src, **clean_task}
                e_id = generate_job_id(rule=episode_rule, data=full_context)
                sess["encode_id"] = e_id

                report_status(
                    state="item",
                    message=f"Encode job ID successfully stabilized: {e_id!r}.",
                    context=LogContext(
                        component="core.create.metadata",
                        log_path=log_path,
                        silent=True,
                        trace_id="metadata",
                        actor=context.get("user"),
                        payload={"encode_id": e_id, "category": category},
                    ),
                )
