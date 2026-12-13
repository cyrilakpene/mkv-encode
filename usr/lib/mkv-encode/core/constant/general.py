from typing import Any
from datetime import datetime, timezone

from common.workspace import initialize_user_workspace  # type: ignore[import-not-found]
from security.hardened_binaries import resolve_hardened_binaries  # type: ignore[import-not-found]
from database.json_pipeline import JSONDatabasePipeline  # type: ignore[import-not-found]
from core.constant.telemetry.calculations.global_calcs import (
    source_mbps,  # type: ignore[import-not-found]
    bitrate_mbps,  # type: ignore[import-not-found]
    calc_global_shrink_factor,  # type: ignore[import-not-found]
)


# ROBUST BITRATE CONVERSION FUNCTION
# Converts raw bit/s values to kb/s, sefely supporting int, float and numeric string types.
def _covert_bitrate(v: Any) -> Any:
    if isinstance(v, (int, float)):
        return v / 1000
    if isinstance(v, str):
        cleaned = "".join(c for c in v.strip() if c.isdigit() or c == ".")
        if cleaned:
            try:
                return float(cleaned) / 1000
            except ValueError:
                pass
    return v


class BaseConfig:

    BINARIES: list[str] = [
        "ffmpeg",
        "ffprobe",
        "x265",
        "mpv",
    ]

    CATEGORY_TYPE_SCHEMA: list[str] = ["movie", "short", "series", "mini-series"]

    MEDIA_FORMAT_SCHEMA: list[str] = [
        "TV",
        "ONA",
        "OVA",
        "Special",
        "Movie",
        "Short Film",
        "TV Special",
        "Miniseries",
        "Documentary",
        "Music Video",
        "PV",
        "Live Performance",
    ]

    MEDIA_ORIGIN_SCHEMA: list[str] = [
        "4K UHD Blu-Ray",
        "Blu-Ray",
        "Japanese Blu-Ray",
        "Italian Blu-Ray",
        "German Blu-Ray",
        "French Blu-Ray",
        "UK Blu-Ray",
        "US Blu-Ray",
        "DVD",
        "HD-DVD",
        "LaserDisc",
        "VHS",
        "WEB-DL",
        "WEBRip",
        "P5 DV WEB-DL",
        "HDRip",
        "HDTV",
        "PDTV",
        "DVB-S",
        "DVB-T",
    ]

    VIDEO_SOURCE_SCHEMA: list[str] = [
        "Original Work",
        "Manga",
        "Light Novel",
        "Novel",
        "Web Manga",
        "Comic",
        "Picture Book",
        "Game",
        "Visual Novel",
        "Card Game",
        "Mobile Game",
        "Music",
        "Radio / Drama CD",
        "Stage Play",
        "Movie",
        "TV Series",
        "Mixed Media",
        "Other",
    ]

    SOURCE_PATH_SCHEMA_EXTENSIONS: list[str] = [
        "mkv",
        "mp4",
        "webm",
        "m2ts",
        "ts",
        "avi",
        "mov",
    ]

    NAMING_CONVENTION_TEMPLATES: dict[str, str] = {
        "series_title": "{name}_s{season:02d}",
        "mini_series_title": "{name}_limited_{year}",
        "series_cour": "{name}_s{season:02d}_c{cour:02d}",
        "episode_title": "e{episode:02d}_{episode_name}",
        "movie": "{name}_{year}",
        "default": "{name}",
    }

    DATABASE_PATHS: dict[str, str] = {
        "identity_root": "category.{media_type}.identity",
        "identity_entry": "category.{media_type}.identity.{series_job_id}",
        "encode_root": "encodes.{media_type}.{series_job_id}",
        "encode_entry": "encodes.{media_type}.{series_job_id}.{episode_job_id}",
        "resolution_path": "categories.{category}.sub_types.{profile}.standard",
        "crf_path": "project_info.standard",
        "vitals_path": "categories.{category}.sub_types.{profile}.vitals",
        "suggestions_path": "project_info.standard.suggestions.type_specific_logic.{category}.{profile}",
        "global_constraints": "project_info.standard.suggestions.global_constraints",
    }

    IDENTITY_COLLECTION_SCHEMA: list[dict[str, Any]] = [
        {
            "key": "year",
            "label": "Enter the video release year",
            "cast": "int",
            "min": 1917,
            "max": datetime.now(timezone.utc).year,
        },
        {
            "key": "director",
            "label": "Enter the director(s)",
            "cast": "list_str",
        },
        {
            "key": "composer",
            "label": "Enter the composer(s)",
            "cast": "list_str",
        },
        {
            "key": "studio",
            "label": "Enter the studio(s)",
            "cast": "list_str",
        },
        {"key": "genre", "label": "Enter the video genre(s)", "cast": "list_str"},
        {
            "key": "production",
            "label": "Enter the production company name(s)",
            "cast": "list_str",
        },
        {
            "key": "network",
            "label": "Enter the broadcast network(s)",
            "cast": "list_str",
        },
        {
            "key": "source",
            "label": "Select the original source of the video",
            "input": "select",
            "choices": VIDEO_SOURCE_SCHEMA,
            "default": "Manga",
            "cols": 4,
            "allow_other": True,
        },
        {
            "key": "licensor",
            "label": "Enter the licensor(s)",
            "cast": "list_str",
        },
        {
            "key": "format",
            "label": "Select the video format",
            "input": "select",
            "choices": MEDIA_FORMAT_SCHEMA,
            "default": "TV",
            "cols": 3,
        },
        {
            "key": "master_type",
            "label": "Select the media origin",
            "input": "select",
            "choices": MEDIA_ORIGIN_SCHEMA,
            "default": "Japanese Blu-Ray",
            "cols": 4,
        },
        {"key": "release_group", "label": "Enter the release group name"},
        {"key": "composition_tag", "label": "Enter the video composition tag"},
    ]

    ENCODER_CONSTRAINTS: dict[str, dict[str, Any]] = {
        "crf": {"min": 0, "max": 51},
        "qcomp": {"min": 0.0, "max": 1.0},
        "me": {"choices": ["dia", "hex", "umh", "star", "sea", "full"]},
        "merange": {"min": 0, "max": 32768},
        "weightb": {"choices": [0, 1]},
        "nr-intra": {"min": 0, "max": 2000},
        "qg-size": {"choices": [8, 16, 32, 64]},
        "rc-lookahead": {"min": 10, "max": 250},
        "bframes": {"min": 0, "max": 16},
        "aq-mode": {"choices": [0, 1, 2, 3, 4]},
        "aq-strength": {"min": 0.0, "max": 2.0},
        "psy-rd": {"min": 0.0, "max": 5.0},
        "psy-rdoq": {"min": 0.0, "max": 50.0},
        "deblock": {"min": -6, "max": 6},
        "sao": {"choices": [0, 1]},
        "cbqpoffs": {"min": -12, "max": 12},
        "crqpoffs": {"min": -12, "max": 12},
        "preset": {
            "choices": [
                "ultrafast",
                "superfast",
                "veryfast",
                "faster",
                "fast",
                "medium",
                "slow",
                "slower",
                "veryslow",
            ]
        },
    }

    CATEGORY_SELECTOR_SCHEMA: list[dict[str, Any]] = [
        {
            "key": "media_type",
            "label": "Select the media type",
            "choices": CATEGORY_TYPE_SCHEMA,
            "input": "select",
            "default": "series",
            "cols": 4,
        }
    ]

    SOURCE_PATH_SCHEMA: list[dict[str, Any]] = [
        {
            "key": "file_path",
            "label": "Enter the path to the video file (movies, anime, shorts, etc.)",
            "cast": "path",
            "is_file": True,
            "extensions": SOURCE_PATH_SCHEMA_EXTENSIONS,
            "critical": True,
        }
    ]

    CATEGORY_SELECTOR_POLICY: list[dict[str, Any]] = [
        {"label": "Category Identification", "schema": CATEGORY_SELECTOR_SCHEMA}
    ]

    IDENTITY_COLLECTION_POLICY: list[dict[str, Any]] = [
        {"label": "Identity Identification", "schema": IDENTITY_COLLECTION_SCHEMA}
    ]

    IDENTITY_STABILITY_MANIFEST: dict[str, Any] = {
        "COMMON": [
            "media_type",
            "name",
            "director",
            "composer",
            "year",
            "studio",
            "production",
            "network",
            "source",
            "format",
            "genre",
            "licensor",
            "release_group",
            "master_type",
            "composition_tag",
        ],
        "CATEGORIES": {
            "series": ["season", "total_episode"],
            "mini-series": ["season", "total_episode"],
            "movie": [],
            "shorts": [],
        },
        "SUB_CATEGORIES": {"simulcast": ["cour"], "uncut": ["is_uncut"]},
    }

    UNIT_CONFIGS: list[dict[str, Any]] = [
        {
            "keys": ["audio.primary.bitrate", "audio.secondary.bitrate"],
            "unit": "kb/s",
            "formula": _covert_bitrate,
        },
        {"keys": ["i_bitrate", "p_bitrate", "b_bitrate", "bitrate"], "unit": "kb/s"},
        {"keys": ["duration"], "unit": "s"},
        {"keys": ["width", "height"], "unit": "px"},
        {"keys": ["fps"], "unit": "fps"},
        {"keys": ["bit_depth"], "unit": "bit"},
        {"keys": ["sampling_rate"], "unit": "Hz"},
        {"keys": ["luma_weight_pct", "chroma_weight_pct"], "unit": "%"},
        {"keys": ["compression_ratio"], "unit": ":1 (ratio)", "compact": True},
    ]

    RE_SOURCE_BPS = r"(?ms)(?:^|\n)\s*Stream\s+#0:0(?:\([^)]*\))?:\s*Video:.*?^\s*BPS(?:-[\w-]+)?\s*:\s*(\d+)"
    RE_SOURCE_BITRATE_KBPS = (
        r"(?mi)(?:^|\n)\s*Duration:[^\n]*?\bbitrate:\s*(\d+(?:\.\d+)?)\s*kb/s"
    )
    RE_SOURCE_BITRATE_MBPS = (
        r"(?mi)(?:^|\n)\s*Duration:[^\n]*?\bbitrate:\s*(\d+(?:\.\d+)?)\s*(?:Mb/s|Mbps)"
    )
    RE_FRAME_I = r"frame I:\s+(\d+),\s+Avg QP:([\d\.]+)\s+kb/s:\s+([\d\.]+)"
    RE_FRAME_P = r"frame P:\s+(\d+),\s+Avg QP:([\d\.]+)\s+kb/s:\s+([\d\.]+)"
    RE_FRAME_B = r"frame B:\s+(\d+),\s+Avg QP:([\d\.]+)\s+kb/s:\s+([\d\.]+)?"
    RE_WEIGHTED_P = r"Weighted P-Frames:\s+Y:([\d\.]+)%\s+UV:([\d\.]+)%"
    RE_FINAL_SUMMARY = (
        r"encoded\s+(\d+)\s+frames.*?,\s+([\d\.]+)\s+kb/s,\s+Avg QP:([\d\.]+)"
    )

    X265_INDUSTRIAL_METRICS: dict[str, dict[str, dict[str, Any]]] = {
        "metrics": {
            "source_bps_raw": {
                "regex": RE_SOURCE_BPS,
                "group": 1,
                "default": 0,
            },
            "source_bitrate_kbps": {
                "regex": RE_SOURCE_BITRATE_KBPS,
                "group": 1,
                "default": 0.0,
            },
            "source_bitrate_mbps": {
                "regex": RE_SOURCE_BITRATE_MBPS,
                "group": 1,
                "default": 0.0,
            },
            "frame_i": {
                "regex": RE_FRAME_I,
                "group": (1, 2, 3),
                "default": [0, 0.0, 0.0],
            },
            "frame_p": {
                "regex": RE_FRAME_P,
                "group": (1, 2, 3),
                "default": [0, 0.0, 0.0],
            },
            "frame_b": {
                "regex": RE_FRAME_B,
                "group": (1, 2, 3),
                "default": [0, 0.0, 0.0],
            },
            "weighted_p": {
                "regex": RE_WEIGHTED_P,
                "group": (1, 2),
                "default": [0.0, 0.0],
            },
            "final_summary": {
                "regex": RE_FINAL_SUMMARY,
                "group": (1, 2, 3),
                "default": [0, 0.0, 0.0],
            },
        },
        "calculations": {
            "global": {
                "source_mbps": source_mbps,
                "bitrate_mbps": bitrate_mbps,
                "shrink_factor": calc_global_shrink_factor,
            }
        },
    }


# [>] EXECUTING PIPELINE INITIALIZATION & DATABASE LOADING
# Register the configuration container.
base_config = BaseConfig()


# HARDENED BINARIES RESOLUTION
# Resolves and validates system binary paths securely using the configuration specifications.
bins = resolve_hardened_binaries(base_config.BINARIES)

config_home, data_home = map(
    str,
    initialize_user_workspace(
        app_name="mkv-encode",
        config_files=["config.json"],
        data_files=["encode.json"],
        system_template_base="/usr/share/mkv-encode/templates",
    ),
)

# CONFIGURATION DATABASE PIPELINE LOADING
# Loads the JSON database pipeline instance for the primary configuration home directory.
config_file = JSONDatabasePipeline.from_file(config_home)

# DATA DATABASE PIPELINE LOADING
# Loads the JSON database pipeline instance for tracking encode records and session data.
encode_file = JSONDatabasePipeline.from_file(data_home)
