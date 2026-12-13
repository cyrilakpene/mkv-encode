from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.user_input import user_input  # type: ignore[import-not-found]
from interface.menu_orchestrator import MenuConfig, UIConfig  # type: ignore[import-not-found]
from security.runtime_pkg import context, log_path  # type: ignore[import-not-found]

# AUDIO SUBSYSTEM: ACRONYM MAPPING DICTIONARY
# This dictionary defines standard format abbreviation mappings and acronyms used across
# audio parsing, UI rendering, and workflow generation modules for display consistency.
# [>] DEFINING ACRONYMS MAPPING DICTIONARY
ACRONYMS = {
    "Dts": "DTS",
    "Flac": "FLAC",
    "Aac": "AAC",
    "Opus": "Opus",
    "Mp3": "MP3",
    "Pcm": "PCM",
}
