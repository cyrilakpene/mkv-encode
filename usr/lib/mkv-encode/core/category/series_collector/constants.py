from typing import Any
from datetime import datetime, timezone

from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.dynamic_collector import collect_dynamic_inputs  # type: ignore[import-not-found]
from security.runtime_pkg import context, log_path  # type: ignore[import-not-found]
from core.create.metadata import DEFAULT_GLOBAL_REGISTRY  # type: ignore[import-not-found]
from core.constant.general import base_config  # type: ignore[import-not-found]
from core.shared.state_synchronizer import sync_state_with_database  # type: ignore[import-not-found]
from core.shared.database_syncer import save_session_to_database  # type: ignore[import-not-found]
from database.metadata_engine import join_metadata_by_signature  # type: ignore[import-not-found]
from database.schema_firewall import filter_schema_by_keys  # type: ignore[import-not-found]


class SeriesConfig:

    VALID_DATE_FROM: int = 1917
    VALID_COUNT_ABOVE: int = 0
    MIN_INT: int = 1
    STANRD_SEASONAL_LENGTH: int = 13
    SERIES_TYPE: dict[str, str] = {"series": "series", "mini-series": "mini-series"}
    SEASONAL_SUB_TYPE_SCHEMA_CHOICES: list[str] = [
        "",
        "n",
        "normal",
        "Normal",
        "o",
        "ova",
        "OVA",
        "s",
        "special",
        "Special",
    ]

    SERIES_IDENTITY_SCHEMA: list[dict[str, Any]] = [
        {"key": "name", "label": "Enter the name of the media", "cast": "str"},
        {
            "key": "season",
            "label": "Enter the season number",
            "cast": "int",
            "min": MIN_INT,
        },
        {
            "key": "total_episode",
            "label": "Enter the total number of episodes",
            "cast": "int",
            "min": MIN_INT,
        },
    ]

    MINI_SERIES_IDENTITY_SCHEMA: list[dict[str, Any]] = [
        {"key": "name", "label": "Enter the name of the media", "cast": "str"},
        {
            "key": "total_episode",
            "label": "Enter the total number of episodes",
            "cast": "int",
        },
        {
            "key": "year",
            "label": "Enter the release year",
            "cast": "int",
            "min": 1927,
            "max": datetime.now(timezone.utc).year,
        },
    ]

    SEASONAL_COUR_SCHEMA: list[dict[str, Any]] = [
        {
            "key": "cour",
            "label": "Enter the cour number",
            "cast": "int",
            "min": VALID_COUNT_ABOVE,
        },
        {
            "key": "cour_length",
            "label": "Enter the cour length",
            "cast": "int",
            "min": MIN_INT,
        },
    ]

    SEASONAL_SUB_TYPE_SCHEMA: list[dict[str, Any]] = [
        {
            "key": "sub_type",
            "label": "Enter the sub-type (Normal (n), OVA (o), or Special (s))",
            "cast": "str",
            "choices": SEASONAL_SUB_TYPE_SCHEMA_CHOICES,
            "critical": True,
            "default": "",
        }
    ]

    NORMAL_SUB_TYPE_STRUCTURE_SCHEMA: list[dict[str, Any]] = [
        {
            "key": "episode",
            "label": "Enter the episode number",
            "cast": "int",
            "critical": True,
            "min": MIN_INT,
        },
        {
            "key": "part",
            "label": "Enter the part number",
            "cast": "int",
            "default": None,
        },
        {
            "key": "episode_name",
            "label": "Enter the episode title",
            "critical": True,
            "min": MIN_INT,
        },
    ]

    MOVIE_SUB_TYPE_STRUCTURE_SCHEMA: list[dict[str, Any]] = [
        {"key": "relation", "label": "What is the narrative link"},
        {"key": "is_canon", "label": "Is this official canon", "cast": "bool"},
        {
            "key": "chronology",
            "label": "What is the chronological position",
            "cast": "float",
        },
    ]

    OVA_SUB_TYPE_STRUCTURE_SCHEMA: list[dict[str, Any]] = [
        {"key": "ova_name", "label": "What is the OVA name"},
        {"key": "origin_source", "label": "What is the distribution channel"},
        {"key": "relation", "label": "What is the narrative link"},
        {"key": "ova_index", "label": "What is the OVA index", "cast": "int"},
        {"key": "is_canon", "label": "Is this official canon", "cast": "bool"},
        {
            "key": "chronology",
            "label": "What is the chronological order",
            "cast": "float",
        },
    ]

    SPECIAL_SUB_TYPE_STRUCTURE_SCHEMA: list[dict[str, Any]] = [
        {"key": "special_name", "label": "What is the special name"},
        {"key": "special_type", "label": "What is the special category"},
        {"key": "relation", "label": "What is the narrative link"},
        {
            "key": "chronology",
            "label": "What is the chronological order",
            "cast": "float",
        },
    ]

    IDENTITY_BRANCHING_POLICY: list[dict[str, Any]] = [
        {
            "label": "Series Identification",
            "condition": {
                "key": "media_type",
                "value": SERIES_TYPE["series"],
                "operator": "==",
            },
            "schema": SERIES_IDENTITY_SCHEMA,
        },
        {
            "label": "Mini-Series Identification",
            "condition": {
                "key": "media_type",
                "value": SERIES_TYPE["mini-series"],
                "operator": "==",
            },
            "schema": MINI_SERIES_IDENTITY_SCHEMA,
        },
    ]

    SEASONAL_COUR_POLICY: list[dict[str, Any]] = [
        {
            "label": "Seasonal Cour Identification",
            "condition": [
                {"key": "media_type", "value": "series", "operator": "=="},
                {
                    "key": "total_episode",
                    "value": STANRD_SEASONAL_LENGTH,
                    "operator": ">",
                },
            ],
            "schema": SEASONAL_COUR_SCHEMA,
        }
    ]

    EPISODE_STRUCTURE_POLICY: list[dict[str, Any]] = [
        {"label": "Episode File Metadata", "schema": SEASONAL_SUB_TYPE_SCHEMA}
    ]

    SEASONAL_SUB_TYPE_POLICY: list[dict[str, Any]] = [
        {
            "label": "Seasonal Sub-Type Structure",
            "condition": {
                "key": "sub_type",
                "value": ["n", "normal", ""],
                "operator": "in",
                "default": "normal",
            },
            "schema": NORMAL_SUB_TYPE_STRUCTURE_SCHEMA,
        },
        {
            "label": "Seasonal Sub-Type Structure",
            "condition": {
                "key": "sub_type",
                "value": ["o", "ova"],
                "operator": "in",
            },
            "transform": {"sub_type": "ova"},
            "schema": OVA_SUB_TYPE_STRUCTURE_SCHEMA,
        },
        {
            "label": "Seasonal Sub-Type Structure",
            "condition": {
                "key": "sub_type",
                "value": ["s", "special"],
                "operator": "in",
            },
            "transform": {"sub_type": "special"},
            "schema": SPECIAL_SUB_TYPE_STRUCTURE_SCHEMA,
        },
    ]

    SERIES_IDENTITY_MAPPING_SYNC: dict[str, dict[str, Any]] = {
        "media_type": {
            "source": "media_type",
            "condition": {
                "operator": "in",
                "value": SERIES_TYPE,
            },
        },
        "name": {
            "source": "name",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "year": {
            "source": "year",
            "condition": {
                "operator": "multi_check",
                "value": {
                    ">": VALID_DATE_FROM,
                    "<": datetime.now(timezone.utc).year,
                    "is_not_empty": None,
                },
            },
        },
        "director": {
            "source": "staff.director",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "composer": {
            "source": "staff.composer",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "studio": {
            "source": "studio",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "production": {
            "source": "production",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "network": {
            "source": "network",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "source": {
            "source": "source",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "format": {
            "source": "format",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "genre": {
            "source": "genre",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "licensor": {
            "source": "licensor",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "total_episode": {
            "source": "attributes.total_episode",
            "condition": {
                "operator": "multi_check",
                "value": {">": VALID_COUNT_ABOVE, "<": 200, "is_not_empty": None},
            },
        },
        "cour": {
            "source": "attributes.cour",
            "condition": {
                "operator": "multi_check",
                "value": {">": VALID_COUNT_ABOVE, "is_not_empty": None},
            },
        },
        "cour_length": {
            "source": "attributes.cour_length",
            "condition": {
                "operator": "multi_check",
                "value": {">": VALID_COUNT_ABOVE, "is_not_empty": None},
            },
        },
        "release_group": {
            "source": "attributes.release_group",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "master_type": {
            "source": "attributes.master_type",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "composition_tag": {
            "source": "attributes.composition_tag",
            "condition": {"operator": "is_not_empty", "value": None},
        },
        "season": {
            "source": "attributes.season",
            "condition": {
                "operator": "multi_check",
                "value": {">": VALID_COUNT_ABOVE, "is_not_empty": None},
            },
        },
    }

    SERIES_IDENTITY_MAPPING_SCHEMA: dict[str, Any] = {
        "session.media_type": "media_type",
        "session.name": "name",
        "session.year": "year",
        "session.director": "staff.director",
        "session.composer": "staff.composer",
        "session.studio": "studio",
        "session.production": "production",
        "session.network": "network",
        "session.source": "source",
        "session.format": "format",
        "session.genre": "genre",
        "session.licensor": "licensor",
        "session.season": "attributes.season",
        "session.total_episode": "attributes.total_episode",
        "session.cour": "attributes.cour",
        "session.cour_length": "attributes.cour_length",
        "session.release_group": "attributes.release_group",
        "session.master_type": "attributes.master_type",
        "session.composition_tag": "attributes.composition_tag",
    }

    SERIES_TECHNICAL_MAPPING_REGISTRY: dict[str, Any] = {
        "registry.task.episode": "general.episode",
        "registry.task.part_number": "general.part_number",
        "registry.task.episode_name": "general.episode_name",
        "registry.task.ova_name": "general.ova_name",
        "registry.task.origin_source": "general.origin_source",
        "registry.task.special_name": "general.special_name",
        "registry.task.special_type": "general.special_type",
        "registry.task.relation": "general.relation",
        "registry.task.ova_index": "general.ova_index",
        "registry.task.is_canon": "general.is_canon",
        "registry.task.chronology": "general.chronology",
        "registry.metadata.vitals.width": "technical.video.width",
        "registry.metadata.vitals.height": "technical.video.height",
        "registry.metadata.vitals.sar": "technical.video.sar",
        "registry.metadata.vitals.dar": "technical.video.dar",
        "registry.metadata.vitals.is_anamorphic": "technical.video.is_anamorphic",
        "registry.vitals.fps": "technical.video.fps",
        "registry.vitals.duration": "technical.video.duration",
        "registry.metadata.vitals.is_interlaced": "technical.video.is_interlaced",
        "registry.metadata.vitals.codec": "technical.video.codec",
        "registry.metadata.vitals.pix_fmt": "technical.video.pixel_format",
        "registry.metadata.vitals.bit_depth": "technical.video.bit_depth",
        "registry.metadata.vitals.chroma_subsampling": "technical.video.chroma_subsampling",
        "registry.metadata.vitals.color_primaries": "technical.video.color_primaries",
        "registry.metadata.vitals.dovi_profile": "technical.video.dovi_profile",
        "registry.metadata.vitals.is_hdr10_plus": "technical.video.is_hdr10_plus",
        "registry.metadata.vitals.is_hdr": "technical.video.is_hdr",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].index": "technical.audio.primary.index",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].language": "technical.audio.primary.language",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].format": "technical.audio.primary.format",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].codec": "technical.audio.primary.codec",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].duration": "technical.audio.primary.duration",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].channels": "technical.audio.primary.channels",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].layout": "technical.audio.primary.layout",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].sampling_rate": "technical.audio.primary.sampling_rate",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].bitrate": "technical.audio.primary.bitrate",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].compression_mode": "technical.audio.primary.compression_mode",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].is_dolby": "technical.audio.primary.is_dolby",
        "registry.metadata.audio[language=eng|jpn|chi|zho|fre].is_dts": "technical.audio.primary.is_dts",
        "registry.metadata.audio[language=jpn|chi|zho|fre].index": "technical.audio.secondary.index",
        "registry.metadata.audio[language=jpn|chi|zho|fre].language": "technical.audio.secondary.language",
        "registry.metadata.audio[language=jpn|chi|zho|fre].format": "technical.audio.secondary.format",
        "registry.metadata.audio[language=jpn|chi|zho|fre].codec": "technical.audio.secondary.codec",
        "registry.metadata.audio[language=jpn|chi|zho|fre].duration": "technical.audio.secondary.duration",
        "registry.metadata.audio[language=jpn|chi|zho|fre].channels": "technical.audio.secondary.channels",
        "registry.metadata.audio[language=jpn|chi|zho|fre].layout": "technical.audio.secondary.layout",
        "registry.metadata.audio[language=jpn|chi|zho|fre].sampling_rate": "technical.audio.secondary.sampling_rate",
        "registry.metadata.audio[language=jpn|chi|zho|fre].bitrate": "technical.audio.secondary.bitrate",
        "registry.metadata.audio[language=jpn|chi|zho|fre].compression_mode": "technical.audio.secondary.compression_mode",
        "registry.metadata.audio[language=jpn|chi|zho|fre].is_dolby": "technical.audio.secondary.is_dolby",
        "registry.metadata.audio[language=jpn|chi|zho|fre].is_dts": "technical.audio.secondary.is_dts",
        "registry.metadata.subtitle.1.index": "technical.subtitle.primary.index",
        "registry.metadata.subtitle.1.language": "technical.subtitle.primary.language",
        "registry.metadata.subtitle.1.title": "technical.subtitle.primary.title",
        "registry.metadata.subtitle.1.is_forced": "technical.subtitle.primary.is_forced",
        "registry.metadata.subtitle.1.format": "technical.subtitle.primary.format",
        "registry.metadata.subtitle.1.bitrate": "technical.subtitle.primary.bitrate",
        "registry.metadata.subtitle.1.frame_rate": "technical.subtitle.primary.frame_rate",
        "registry.metadata.subtitle.1.count_of_elements": "technical.subtitle.primary.count_of_elements",
        "registry.metadata.subtitle.1.compression_mode": "technical.subtitle.primary.compression_mode",
        "registry.metadata.subtitle.1.is_sdh": "technical.subtitle.primary.is_sdh",
        "registry.metadata.subtitle.2.index": "technical.subtitle.secondary.index",
        "registry.metadata.subtitle.2.language": "technical.subtitle.secondary.language",
        "registry.metadata.subtitle.2.title": "technical.subtitle.secondary.title",
        "registry.metadata.subtitle.2.is_forced": "technical.subtitle.secondary.is_forced",
        "registry.metadata.subtitle.2.format": "technical.subtitle.secondary.format",
        "registry.metadata.subtitle.2.bitrate": "technical.subtitle.secondary.bitrate",
        "registry.metadata.subtitle.2.frame_rate": "technical.subtitle.secondary.frame_rate",
        "registry.metadata.subtitle.2.count_of_elements": "technical.subtitle.secondary.count_of_elements",
        "registry.metadata.subtitle.2.compression_mode": "technical.subtitle.secondary.compression_mode",
        "registry.metadata.subtitle.2.is_sdh": "technical.subtitle.secondary.is_sdh",
        "registry.profile.active.standard.resolution": "vital.standard.resolution.value",
        "registry.modified.resolution.reason": "vital.standard.resolution.reason",
        "registry.profile.active.standard.crf": "vital.standard.crf.value",
        "registry.modified.crf.reason": "vital.standard.crf.reason",
        "registry.profile.active.standard.preset": "vital.standard.preset.value",
        "registry.modified.preset.reason": "vital.standard.preset.reason",
        "registry.profile.active.x265.aq-mode": "vital.x265_setting.aq-mode.value",
        "registry.modified.aq-mode.reason": "vital.x265_setting.aq-mode.reason",
        "registry.profile.active.x265.psy-rd": "vital.x265_setting.psy-rd.value",
        "registry.modified.psy-rd.reason": "vital.x265_setting.psy-rd.reason",
        "registry.profile.active.x265.qg-size": "vital.x265_setting.qg-size.value",
        "registry.modified.qg-size.reason": "vital.x265_setting.qg-size.reason",
        "registry.profile.active.x265.deblock": "vital.x265_setting.deblock.value",
        "registry.modified.deblock.reason": "vital.x265_setting.deblock.reason",
        "registry.profile.active.x265.sao": "vital.x265_setting.sao.value",
        "registry.modified.sao.reason": "vital.x265_setting.sao.reason",
        "registry.profile.active.x265.cbqpoffs": "vital.x265_setting.cbqpoffs.value",
        "registry.modified.cbqpoffs.reason": "vital.x265_setting.cbqpoffs.reason",
        "registry.profile.active.x265.crqpoffs": "vital.x265_setting.crqpoffs.value",
        "registry.modified.crqpoffs.reason": "vital.x265_setting.crqpoffs.reason",
        "registry.profile.active.x265.aq-strength": "vital.x265_setting.aq-strength.value",
        "registry.modified.aq-strength.reason": "vital.x265_setting.aq-strength.reason",
        "registry.profile.active.x265.tune": "vital.x265_setting.tune.value",
        "registry.modified.tune.reason": "vital.x265_setting.tune.reason",
        "registry.profile.active.x265.bframes": "vital.x265_setting.bframes.value",
        "registry.modified.bframes.reason": "vital.x265_setting.bframes.reason",
        "registry.profile.active.x265.rc-lookahead": "vital.x265_setting.rc-lookahead.value",
        "registry.modified.rc-lookahead.reason": "vital.x265_setting.rc-lookahead.reason",
        "registry.profile.active.x265.psy-rdoq": "vital.x265_setting.psy-rdoq.value",
        "registry.modified.psy-rdoq.reason": "vital.x265_setting.psy-rdoq.reason",
        "registry.profile.active.x265.qcomp": "vital.x265_setting.qcomp.value",
        "registry.modified.qcomp.reason": "vital.x265_setting.qcomp.reason",
        "registry.profile.active.x265.nr-inter": "vital.x265_setting.nr-inter.value",
        "registry.modified.nr-inter.reason": "vital.x265_setting.nr-inter.reason",
        "registry.profile.active.x265.nr-intra": "vital.x265_setting.nr-intra.value",
        "registry.modified.nr-intra.reason": "vital.x265_setting.nr-intra.reason",
        "registry.profile.active.x265.limit-sao": "vital.x265_setting.limit-sao.value",
        "registry.modified.limit-sao.reason": "vital.x265_setting.limit-sao.reason",
        "registry.profile.active.x265.pbratio": "vital.x265_setting.pbratio.value",
        "registry.modified.pbratio.reason": "vital.x265_setting.pbratio.reason",
        "registry.profile.active.x265.ipratio": "vital.x265_setting.ipratio.value",
        "registry.modified.ipratio.reason": "vital.x265_setting.ipratio.reason",
        "registry.metadata.manifest.frame_i.0": "performance_metrics.frame_i.i_frame_count",
        "registry.metadata.manifest.frame_i.1": "performance_metrics.frame_i.i_qp",
        "registry.metadata.manifest.frame_i.2": "performance_metrics.frame_i.i_bitrate",
        "registry.metadata.manifest.frame_p.0": "performance_metrics.frame_p.p_frame_count",
        "registry.metadata.manifest.frame_p.1": "performance_metrics.frame_p.p_qp",
        "registry.metadata.manifest.frame_p.2": "performance_metrics.frame_p.p_bitrate",
        "registry.metadata.manifest.frame_b.0": "performance_metrics.frame_b.b_frame_count",
        "registry.metadata.manifest.frame_b.1": "performance_metrics.frame_b.b_qp",
        "registry.metadata.manifest.frame_b.2": "performance_metrics.frame_b.b_bitrate",
        "registry.metadata.manifest.weighted_p.0": "performance_metrics.weighted_p.luma_weight_pct",
        "registry.metadata.manifest.weighted_p.1": "performance_metrics.weighted_p.chroma_weight_pct",
        "registry.metadata.manifest.weighted_b.0": "performance_metrics.weighted_b.luma_weight_pct",
        "registry.metadata.manifest.weighted_b.1": "performance_metrics.weighted_b.chroma_weight_pct",
        "registry.metadata.manifest.final_summary.0": "performance_metrics.final_summary.frame_count",
        "registry.metadata.manifest.final_summary.1": "performance_metrics.final_summary.bitrate",
        "registry.metadata.manifest.final_summary.2": "performance_metrics.final_summary.avg_qp",
        "registry.metadata.manifest.ref_frames": "performance_metrics.ref_frames",
        "registry.metadata.manifest.shrink_factor": "performance_metrics.compression_ratio",
    }


series_config = SeriesConfig()
