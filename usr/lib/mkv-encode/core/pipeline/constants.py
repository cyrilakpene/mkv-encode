from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.user_input import user_input  # type: ignore[import-not-found]
from interface.dynamic_collector import collect_dynamic_inputs  # type: ignore[import-not-found]
from security.runtime_pkg import RuntimeContext, context, log_path  # type: ignore[import-not-found]
from database.json_pipeline import JSONDatabasePipeline  # type: ignore[import-not-found]
from database.metadata_engine import join_metadata_by_signature  # type: ignore[import-not-found]
from core.constant.general import base_config, encode_file  # type: ignore[import-not-found]
from core.constant.shared import shared_config  # type: ignore[import-not-found]
from core.category.series_collector import getting_series_inputs, series_config  # type: ignore[import-not-found]
from core.shared.archival_resolver import resolve_archival_mapping  # type: ignore[import-not-found]
from core.shared.database_syncer import save_session_to_database  # type: ignore[import-not-found]
from core.create.metadata import create_global_registry, DEFAULT_GLOBAL_REGISTRY  # type: ignore[import-not-found]
from core.encode.video_encode import start_video_encode  # type: ignore[import-not-found]
from core.encode.audio_encode import start_audio_encode  # type: ignore[import-not-found]
from core.encode.subtitle_encode import start_subtitle_encode  # type: ignore[import-not-found]

registry_runtime_context = RuntimeContext(
    target_group="users",
    base_dir="~/.log/mkv-encode/registry",
    max_log_days=7,
    skip_security_checks=True,
    log_format="json"
).bootstrap()
registry_log_path = registry_runtime_context.session_path
