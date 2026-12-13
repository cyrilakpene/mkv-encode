from collections.abc import Callable

from .registry import ACRONYMS  # type: ignore[import-not-found]
from .constants import MenuConfig, UIConfig  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: PROFILE SELECTION PROMPT ORCHESTRATION
# This utility constructs structured entry strategy mappings, configures and executes the
# interactive UI menu pipeline for profile selection, and reports telemetry logging upon resolution.
# [>] EXECUTING PROFILE SELECTION PROMPT
def prompt_profile_selection(
    root_key: str,
    available_subtypes: list[str],
) -> str | None:
    """
    Constructs structured option mappings, executes the UI menu configuration pipeline,
    and handles telemetry logging for the selected profile.

    Args:
        root_key (str): The master root architectural key (e.g., 'DOLBY_VISION_HDR').
        available_subtypes (list[str]): A list of available sub-type options to display.

    Returns:
        str | None: The selected profile string key, or None if selection is aborted.
    """
    # STRATEGY MAPPING & ENTRY STRUCTURE CONSTRUCTION
    # Maps each available subtype key to an execution callback for the menu action.
    profile_options: dict[str, Callable[[], str]] = {
        key: (lambda k=key: k) for key in available_subtypes
    }

    # MENU CONFIGURATION INITIALIZATION
    # Initializes MenuConfig with explicit template blueprints, critical enforcement, and layout configurations.
    config = MenuConfig(
        options=profile_options,
        title=f"{root_key.replace('_', ' ').upper()} PIPELINE",
        critical=True,
        shorthand=False,
        template="{key}: {label}",
        ui_config=UIConfig(
            acronyms=ACRONYMS,
            id_type="auto_int",
            cols=1,
        ),
    )

    # MENU EXECUTION & STRATEGY DISPATCH
    # Executes the interactive menu configuration pipeline to capture user profile selection.
    selected_profile: str | None = config.execute()
    return selected_profile
