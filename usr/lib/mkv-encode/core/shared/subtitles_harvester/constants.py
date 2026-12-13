from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.menu_orchestrator import MenuConfig, UIConfig  # type: ignore[import-not-found]
from security.runtime_pkg import context, log_path  # type: ignore[import-not-found]

# SUBTITLE SUBSYSTEM: ACRONYM MAPPING DICTIONARY
# This dictionary defines standard format abbreviation mappings and acronyms used across
# subtitle parsing, UI rendering, and workflow generation modules for display consistency.
# [>] DEFINING ACRONYMS MAPPING DICTIONARY
ACRONYMS = {
    "Ass": "ASS",
    "Srt": "SRT",
    "Pgssub": "PGS",
    "Subrip": "SubRip",
    "Vobsub": "VobSub",
}
