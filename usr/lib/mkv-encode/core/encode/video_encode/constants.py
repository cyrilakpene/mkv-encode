from typing import Any

from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.user_input import user_input  # type: ignore[import-not-found]
from interface.prompt_engine import DynamicMenuEngine  # type: ignore[import-not-found]
from interface.menu_orchestrator import menu_router, RouterOptions, MenuConfig, UIConfig  # type: ignore[import-not-found]
from interface.heuristic_renderer import heuristic_grid_renderer, Schema, Section, Entry  # type: ignore[import-not-found]
from security.runtime_pkg import log_path  # type: ignore[import-not-found]
from security.executor import run_secure_cmd  # type: ignore[import-not-found]
from database.config_distiller import fetch_filtered  # type: ignore[import-not-found]
from core.constant.general import base_config, bins, config_file  # type: ignore[import-not-found]
from core.constant.telemetry import telemetry  # type: ignore[import-not-found]
from core.create.metadata import create_global_registry, DEFAULT_GLOBAL_REGISTRY  # type: ignore[import-not-found]
from core.create.builders import build_vf_chain, build_cli_flags, build_x265_string  # type: ignore[import-not-found]
from core.create.suggestions import generate_suggestions  # type: ignore[import-not-found]
from core.shared.media_probe import probe_file_vitals, ProbeScope  # type: ignore[import-not-found]
from core.shared.profile_selector import run_profile_selector  # type: ignore[import-not-found]
from core.shared.execute_binary import execute_x265_binary_direct  # type: ignore[import-not-found]
from core.shared.preview_video import execute_preview_segment  # type: ignore[import-not-found]
from core.shared.user_overrides import apply_user_overrides  # type: ignore[import-not-found]
from core.shared.justification_synthesizer import synthesize_technical_reasons  # type: ignore[import-not-found]
from common.generator import generate_job_id  # type: ignore[import-not-found]
from common.preview_generator import get_preview_schema  # type: ignore[import-not-found]
from common.telemetry_engine import gather_industrial_telemetry  # type: ignore[import-not-found]

RESOLUTION_PATH = base_config.DATABASE_PATHS.get("resolution_path", "")
CRF_PATH = base_config.DATABASE_PATHS.get("crf_path", "")
VITAL_RULE = base_config.DATABASE_PATHS.get("vitals_path", "")
DECISION_MAKER_RULE = base_config.DATABASE_PATHS.get("decision_maker_path", "")
FFMPEG_INDUSTRIAL_METRICS = telemetry.FFMPEG_INDUSTRIAL_METRICS
X265_INDUSTRIAL_METRICS = base_config.X265_INDUSTRIAL_METRICS

# PREVIEW SUBSYSTEM: WORKFLOW CONFIGURATION GRAPH
# Defines the non-linear, config-driven state graph for the interactive temporal preview subsystem,
# managing state transitions, execution modes, and available interactive prompt selections.
PREVIEW_WORKFLOW_CONFIG: dict[str, Any] = {
    "preview_loop": {
        # WORKFLOW ENTRY POINT
        # Sets the initial state to an interactive entry prompt offering render, tune, or back choices.
        "initial_state": "entry",
        "prompts": {
            # INITIAL ENTRY PROMPT
            # Presents compact r/t/b options on the first run before any segment has been encoded.
            "entry": {
                "mode": "interactive",
                "options": ["r", "t", "b"],
                "default": "r",
                "transitions": {
                    "r": "render",  # Triggers temporal preview generation
                    "t": "tune_pre",  # Opens parameter tuning (pre-render stage)
                    "b": "back_to_profile",  # Returns to profile selection without ending session
                },
            },
            # PRE-RENDER MENU (NO PLAY YET)
            # Displayed if you tuned parameters before rendering; shows compact options except play.
            "pre_render_menu": {
                "mode": "interactive",
                "options": ["r", "s", "t", "b", "c"],
                "default": "r",
                "transitions": {
                    "r": "render",  # Triggers temporal preview generation
                    "s": "skip",  # Bypasses preview and commits
                    "t": "tune_pre",  # Further tuning adjustments
                    "b": "back_to_profile",  # Returns to profile selection without ending session
                    "c": "commit",  # Finalizes and commits
                },
            },
            # AUTOMATIC RENDER STATE
            # Executes render_handler to build the preview segment, then unlocks the full menu (including play).
            "render": {
                "mode": "automatic",
                "transitions": {
                    "default": "post_render_menu"  # Moves to full menu once segment is encoded
                },
            },
            # TUNING STATE (PRE-RENDER)
            # Processes parameter overrides before a render exists, routing back to the pre-render menu.
            "tune_pre": {
                "mode": "automatic",
                "transitions": {
                    "default": "pre_render_menu"  # Returns to menu without play option
                },
            },
            # TUNING STATE (POST-RENDER)
            # Processes parameter overrides after a render exists, returning to post-render menu instead of auto-rendering.
            "tune_post": {
                "mode": "automatic",
                "transitions": {
                    "default": "post_render_menu"  # Returns to post-render options menu after tuning
                },
            },
            # FULL POST-RENDER MENU (STREAMLINED OPTIONS)
            # Displayed once a preview segment has been successfully rendered; includes render, tune, play, back, and commit.
            "post_render_menu": {
                "mode": "interactive",
                "options": ["r", "t", "p", "b", "c"],
                "default": "c",
                "transitions": {
                    "r": "render",  # Re-renders with updated settings
                    "t": "tune_post",  # Tunes parameters (post-render stage)
                    "p": "play",  # Launches MPV preview playback
                    "b": "back_to_profile",  # Returns to profile selection without ending session
                    "c": "commit",  # Finalizes production encoding
                },
            },
            # BACK TO PROFILE STATE CONFIGURATION
            # Automatically flags profile re-selection and exits the preview loop without locking or committing.
            "back_to_profile": {
                "mode": "automatic",
                "transitions": {
                    "default": None  # Exits preview loop to re-select encoding profile
                },
            },
            # PLAY STATE CONFIGURATION
            # Automatically executes media player inspection and returns control to the full menu.
            "play": {
                "mode": "automatic",
                "transitions": {
                    "tune": "tune_post",  # Routes to tuning if requested post-play
                    "default": "post_render_menu",  # Returns back to full options menu
                },
            },
            # SKIP STATE CONFIGURATION
            # Automatically logs preview bypass and routes to loop termination/commit.
            "skip": {
                "mode": "automatic",
                "transitions": {"default": None},  # Exits loop and triggers commit
            },
            # COMMIT STATE CONFIGURATION
            # Automatically finalizes archival locks and terminates the workflow loop.
            "commit": {
                "mode": "automatic",
                "transitions": {
                    "default": None  # Terminates workflow loop successfully
                },
            },
        },
    }
}
