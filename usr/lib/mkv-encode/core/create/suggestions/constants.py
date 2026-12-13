from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from security.runtime_pkg import context, log_path  # type: ignore[import-not-found]
from database.json_pipeline import JSONDatabasePipeline  # type: ignore[import-not-found]
from database.config_distiller import fetch_filtered  # type: ignore[import-not-found]
from core.constant.general import base_config, config_file  # type: ignore[import-not-found]
from core.constant.telemetry import VECTOR_MAP, CONTEXT_CONSTRAINTS  # type: ignore[import-not-found]

# PRIORITY & SPECIFICITY RANKING HELPERS: SUGGESTION PRECEDENCE & DEDUPLICATION
# Ranks candidate tuning suggestions by rule priority tier and context specificity so
# overlapping rules (such as global transparency_floor vs. crf_transparency_recovery) resolve cleanly.
PRIORITY_RANK: dict[str, int] = {
    "critical": 3,
    "high": 2,
    "standard": 1,
}

CRF_PATH = base_config.DATABASE_PATHS.get("crf_path", "")
