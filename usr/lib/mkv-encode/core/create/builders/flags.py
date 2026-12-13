# KEY-MAPPING REGISTRY: FLAG RESOLUTION
# Defines the mapping between internal Vitals keys and x265 CLI flags.
TARGET_FLAGS: dict[str, str] = {
    "crf": "-crf",
    "preset": "-preset",
    "tune": "-tune",
    "profile": "-profile",
}

# DEFENSIVE FILTERING: NON-CLI METADATA REGISTRY
# We define a 'Forbidden List' of keys that are utilized for internal
# orchestrator logic and VF-chain synthesis but are NOT valid
# x265 CLI arguments. This prevents 'Unknown Option' fatal errors.
FORBIDDEN_KEYS = {
    "placebo_scaling",
    "strategy",
    "target_res",
    "target_fps",
    "source_path",
    "active_profile",
    "video_signal_type_preset",  # Managed via VUI tagging, not params
}
