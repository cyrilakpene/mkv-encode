from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from security.runtime_pkg import log_path  # type: ignore[import-not-found]
from core.shared.subtitles_harvester import orchestrator_subtitle_harvest  # type: ignore[import-not-found]
from core.shared.subtitle_extractor import execute_subtitle_extraction  # type: ignore[import-not-found]
from core.create.metadata import create_global_registry, DEFAULT_GLOBAL_REGISTRY  # type: ignore[import-not-found]

# KEYWORD INITIALIZATION: SIGN & SONG IDENTIFIERS
# Defines the tuple of keywords used to identify song lyrics or forced signs in track titles.
SIGN_SONG_KEYBOARD = ("sign", "song", "op/ed", "opening", "ending")
