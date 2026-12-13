from typing import Any, cast

from .constants import fetch_filtered, config_file  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: INDUSTRIAL VITALS & BASELINE HARVESTER
# This module extracts authoritative vitals and encoding baselines from reference configuration stores
# and unifies them into a composite reference database for parameter rationale lookup.
# [>] EXECUTING VITALS & STANDARDS HARVESTING
def harvest_vitals_and_standards(
    session: dict[str, Any], all_keys: list[str]
) -> dict[str, Any]:
    """
    Harvests authoritative vitals and standard encoding baselines from configuration files
    and unifies them into a composite database.

    Args:
        session (dict[str, Any]): Session dictionary containing vital and standard path pointers.
        all_keys (list[str]): List of key vectors isolated across active profile layers.

    Returns:
        dict[str, Any]: Unified composite database mapping parameter keys to baseline metadata structures.
    """
    # PATH RESOLUTION: POINTER ACQUISITION
    # Retrieves file paths for vitals and encoding standards from the active session dictionary.
    vital_path: str = session.get("vital_path", "")
    standard_path: str = session.get("standard_path", "")

    # DATA DISTILLATION: HARVESTING AUTHORITATIVE VITALS
    # Fetches filtered vital configuration metrics from the vital path using pattern matching and target keys.
    vitals_database: dict[str, Any] = fetch_filtered(
        path=vital_path,
        source=cast(dict[str, Any], config_file),
        patterns=["//_", "#"],
        target_keys=all_keys,
        global_merge=True,
    )

    # TARGETED EXTRACTION: ISOLATING ENCODING PRIMITIVES
    # Extracts raw standard encoding primitives (such as CRF, preset, and resolution) from the standard path.
    standard_raw: dict[str, Any] = fetch_filtered(
        path=standard_path,
        source=cast(dict[str, Any], config_file),
        patterns=[],
        target_keys=["//_crf", "//_preset", "//_resolution"],
        flatten_atomic=False,
    )

    # SCHEMA HARMONIZATION: ATOMIC RESTRUCTURING
    # Strips leading comment markers from standard keys and restructures values into rationale metadata dictionaries.
    standard_database: dict[str, Any] = {
        key.lstrip("//_"): {"reason": standard_raw[key]} for key in standard_raw
    }

    # ATOMIC MERGE: UNIFYING COMPOSITE REFERENCE DATABASE
    # Combines the harvested vitals database and the restructured standard database into a unified dictionary.
    return vitals_database | standard_database
