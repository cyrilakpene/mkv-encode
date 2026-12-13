from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from security.runtime_pkg import log_path  # type: ignore[import-not-found]
from core.shared.audio_harvester import orchestrate_audio_extraction  # type: ignore[import-not-found]
from core.shared.audio_extractor import execute_audio_extraction  # type: ignore[import-not-found]
from core.create.metadata import create_global_registry, DEFAULT_GLOBAL_REGISTRY  # type: ignore[import-not-found]

# AUDIO ENCODE SUBSYSTEM: CONSTANTS & LOGGING CONTEXT
# Defines shared constants and telemetry utilities for audio asset extraction and transcoding.
# [>] DEFINING AUDIO ENCODE CONSTANTS
DEFAULT_AUDIO_CODEC = "opus"
DEFAULT_BITRATE = "256k"
