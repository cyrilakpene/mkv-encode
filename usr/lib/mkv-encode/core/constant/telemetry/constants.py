from typing import Any

FFMPEG_RE_EXTRACTION: dict[str, dict[str, Any]] = {
    "source_video_stream_data": {
        "regex": r"Input\s+#0.*?Stream\s+#0:0.*?Video:\s*(\w+).*?,\s*([\w\d]+)\((.+?)\),\s*(\d+x\d+).*?(\d+(?:\.\d+)?) fps",
        "group": (1, 2, 3, 4, 5),
        "strict": True,
    },
    "source_encoder_info": {
        "regex": r"Input\s+#0.*?Video:.*?encoder\s+:\s+Lavc([\d\.]+)\s+([\w\d]+)",
        "group": (1, 2),
        "default": ["unknown", "unknown"],
    },
    "source_bps_raw": {
        "regex": r"Input\s+#0.*?Video:.*?BPS(?:-[\w-]+)?\s*:\s*(\d+)",
        "group": 1,
        "strict": True,
    },
    "source_duration_raw": {
        "regex": r"Input\s+#0.*?Video:.*?DURATION(?:-[\w-]+)?\s*:\s*(\d{2}:\d{2}:\d{2}\.\d+)",
        "group": 1,
        "strict": True,
    },
    "source_frame_count": {
        "regex": r"Input\s+#0.*?Video:.*?NUMBER_OF_FRAMES(?:-[\w-]+)?\s*:\s*(\d+)",
        "group": 1,
        "strict": True,
    },
    "source_total_bytes": {
        "regex": r"Input\s+#0.*?Video:.*?NUMBER_OF_BYTES(?:-[\w-]+)?\s*:\s*(\d+)",
        "group": 1,
        "strict": True,
    },
    "encoder_profile_details": {
        "regex": r"x265\s+\[info\]:\s+([^\n]*?)\s+profile,\s+Level-([\d.]+)\s+\((.*?)\s+tier\)",
        "group": (1, 2, 3),
    },
    "thread_count": {
        "regex": r"Thread pool created using (\d+) threads",
        "group": 1,
    },
    "slice_count": {
        "regex": r"Slices\s+:\s+(\d+)",
        "group": 1,
    },
    "concurrency_features": {
        "regex": r"frame threads / pool features\s+:\s+(\d+)\s+/\s+(\w+)\((\d+)\s+rows\)",
        "group": (1, 2, 3),
    },
    "cu_dimensions": {
        "regex": r"Coding QT: max CU size, min CU size\s+:\s+(\d+)\s+/\s+(\d+)",
        "group": (1, 2),
    },
    "tu_topology": {
        "regex": r"Residual QT: max TU size, max depth\s+:\s+(\d+)\s+/\s+(\d+)\s+inter\s+/\s+(\d+)\s+intra",
        "group": (1, 2, 3),
    },
    "motion_estimation": {
        "regex": r"ME / range / subpel / merge\s+:\s+(\w+)\s+/\s+(\d+)\s+/\s+(\d+)\s+/\s+(\d+)",
        "group": (1, 2, 3, 4),
    },
    "keyframe_config": {
        "regex": r"Keyframe min / max / scenecut / bias\s+:\s+(\d+)\s+/\s+(\d+)\s+/\s+(\d+)\s+/\s+([\d\.]+)",
        "group": (1, 2, 3, 4),
    },
    "chroma_qp_offsets": {
        "regex": r"Cb/Cr QP Offset\s+:\s+(-?\d+)\s+/\s+(-?\d+)",
        "group": (1, 2),
    },
    "temporal_buffer_config": {
        "regex": r"Lookahead / bframes / badapt\s+:\s+(\d+)\s+/\s+(\d+)\s+/\s+(\d+)",
        "group": (1, 2, 3),
    },
    "weighting_hierarchy": {
        "regex": r"b-pyramid / weightp / weightb\s+:\s+(\d+)\s+/\s+(\d+)\s+/\s+(\d+)",
        "group": (1, 2, 3),
    },
    "reference_constraints": {
        "regex": r"References / ref-limit\s+cu / depth\s+:\s+(\d+)\s+/\s+(\w+)\s+/\s+(\w+)",
        "group": (1, 2, 3),
    },
    "adaptive_quantization": {
        "regex": r"AQ: mode / str / qg-size / cu-tree\s+:\s+(\d+)\s+/\s+([\d\.]+)\s+/\s+(\d+)\s+/\s+(\d+)",
        "group": (1, 2, 3, 4),
    },
    "rate_control_config": {
        "regex": r"Rate Control / qCompress\s+:\s+CRF-([\d.]+)\s+/\s+([\d.]+)",
        "group": (1, 2),
    },
    "psychovisual_tuning": {
        "regex": r"x265\s+\[info\]:\s+tools:\s+rd=(\d+)\s+psy-rd=([\d\.]+)(?:\s+(.*?))?(?:\s+rdoq=(\d+))?(?:\s+psy-rdoq=([\d\.]+))?$",
        "group": (3, 1, 2, 4, 5),
    },
    "bitstream_tools": {
        "regex": r"^(?=.*rskip\s+([\w=]+))?(?=.*nr-inter=(\d+))?(?=.*(signhide))?(?=.*(tmvp))?(?=.*(strong-intra-smoothing))?(?=.*lslices=(\d+))?.*",
        "group": (1, 2, 3, 4, 5, 6),
    },
    "deblocking_filter": {
        "regex": r"deblock\(tC=(-?\d+):B=(-?\d+)\)",
        "group": (1, 2),
    },
    "sao_enabled": {
        "regex": r"\bsao\b",
        "group": 0,
    },
    "preview_video_stream_data": {
        "regex": r"Output\s+#0.*?Stream\s+#0:0.*?Video:\s*(\w+).*?,\s*([\w\d]+)\((.+?)\),\s*(\d+x\d+).*?(\d+(?:\.\d+)?) fps",
        "group": (1, 2, 3, 4, 5),
        "strict": True,
    },
    "preview_encoder_info": {
        "regex": r"Output\s+#0.*?Video:.*?encoder\s+:\s+Lavc([\d\.]+)\s+([\w\d]+)",
        "group": (1, 2),
        "default": ["unknown", "unknown"],
    },
    "preview_bps_raw": {
        "regex": r"(?:Output\s+#0.*?Video:.*?BPS(?:-[\w-]+)?\s*:\s*|encoded\s+\d+\s+frames\s+in\s+[\d\.]+\s*s\s+\([\d\.]+\s+fps\),\s+)(\d+(?:\.\d+)?)",
        "group": 1,
    },
    "preview_duration_raw": {
        "regex": r"(?:Output\s+#0.*?Video:.*?DURATION(?:-[\w-]+)?\s*:\s*|Lsize=\s*\S+\s+time=)(\d{2}:\d{2}:\d{2}\.\d+)",
        "group": 1,
    },
    "preview_frame_count": {
        "regex": r"(?:Output\s+#0.*?Video:.*?NUMBER_OF_FRAMES(?:-[\w-]+)?\s*:\s*|encoded\s+)(\d+)(?:\s+frames)?",
        "group": 1,
    },
    "preview_total_bytes": {
        "regex": r"(?:Output\s+#0.*?Video:.*?NUMBER_OF_BYTES(?:-[\w-]+)?\s*:\s*|video:)(\d+)(?:KiB)?",
        "group": 1,
    },
    "iframe_stats": {
        "regex": r"frame I:\s+(\d+),\s+Avg QP:([\d\.]+)\s+kb/s:\s+([\d\.]+)",
        "group": (1, 2, 3),
    },
    "pframe_stats": {
        "regex": r"frame P:\s+(\d+),\s+Avg QP:([\d\.]+)\s+kb/s:\s+([\d\.]+)",
        "group": (1, 2, 3),
    },
    "bframe_stats": {
        "regex": r"frame B:\s+(\d+),\s+Avg QP:([\d\.]+)\s+kb/s:\s+([\d\.]+)",
        "group": (1, 2, 3),
    },
    "weighted_p_stats": {
        "regex": r"Weighted P-Frames:\s+Y:([\d\.]+)%\s+UV:([\d\.]+)%",
        "group": (1, 2),
    },
    "execution_telemetry": {
        "regex": r"encoded\s+(\d+)\s+frames\s+in\s+([\d\.]+)s\s+\(([\d\.]+)\s+fps\),\s+([\d\.]+)\s+kb/s,\s+Avg\s+QP:([\d\.]+)",
        "group": (1, 2, 3, 4, 5),
    },
}


# ARCHIVAL VECTOR REGISTRY: TELEMETRY NAVIGATION MAP
# This map functions as the resolution layer between structured telemetry
# arrays and the Suggester's flat logic namespace. It enables the engine
# to "reach into" regex-captured tuples to target specific encoder variables.
VECTOR_MAP: dict[str, tuple[str, int]] = {
    "preset": ("encoding_profile_config", 0),
    "cbqpoffs": ("chroma_qp_offsets", 0),
    "crqpoffs": ("chroma_qp_offsets", 1),
    "rc_lookahead": ("temporal_buffer_config", 0),
    "bframes": ("temporal_buffer_config", 1),
    "aq_mode": ("adaptive_quantization", 0),
    "aq_strength": ("adaptive_quantization", 1),
    "qg_size": ("adaptive_quantization", 2),
    "crf": ("rate_control_config", 0),
    "qcomp": ("rate_control_config", 1),
    "psy_rd": ("psychovisual_tuning", 2),
    "psy_rdoq": ("psychovisual_tuning", 4),
    "deblock_alpha": ("deblocking_filter", 0),
    "deblock_beta": ("deblocking_filter", 1),
    "sao": ("sao_enabled", 0),
    "weightb": ("weighting_hierarchy", 2),
    "me": ("motion_estimation", 0),
    "nr_inter": ("bitstream_tools", 1),
    "avg_qp": ("execution_telemetry", 4),
    "p_qp": ("pframe_stats", 1),
}

# ARCHIVAL_SAFETY_REGISTRY
# This registry maps context paths to specific safety floors.
# It prevents the heuristic engine from suggesting values that
# would compromise visual integrity for marginal bitrate gains.
ConstraintRule = dict[str, float | int | str]
ContextConstraintMap = dict[str, dict[str, ConstraintRule | float]]

CONTEXT_CONSTRAINTS: ContextConstraintMap = {
    "MODERN_DIGITAL_HDR_720": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 140,
            "label": "LOOKAHEAD_WINDOW_CAP",
        },
        "psy_rd": {
            "min": 1.2,
            "max": 3.0,
            "label": "PERCEPTUAL_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 1.5,
            "max": 8.0,
            "label": "TEXTURE_ENERGY_ANCHOR",
        },
        "aq_strength": {
            "min": 0.6,
            "max": 1.5,
            "label": "SHADOW_GRADIENT_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -6,
            "max": -1,
            "label": "BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -6,
            "max": -1,
            "label": "RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -4,
            "max": 0,
            "label": "DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -4,
            "max": 0,
            "label": "DEBLOCK_BETA_OFFSET",
        },
        "bframes": {
            "min": 4,
            "max": 16,
            "label": "MAX_CONSECUTIVE_BFRAMES",
        },
        "qcomp": {
            "min": 0.68,
            "max": 0.85,
            "label": "COMPLEXITY_CURVE_COMPRESSION",
        },
        "bitrate_plateau_threshold": 0.025,
    },
    "DV_VINTAGE_FILM_HDR_720": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 160,
            "label": "GRAIN_LOOKAHEAD_WINDOW_CAP",
        },
        "psy_rd": {
            "min": 1.8,
            "max": 3.5,
            "label": "GRAIN_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 2.0,
            "max": 12.0,
            "label": "GRAIN_TEXTURE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.8,
            "max": 1.6,
            "label": "GRAIN_VARIANCE_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -6,
            "max": -1,
            "label": "BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -6,
            "max": -1,
            "label": "RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -4,
            "max": -1,
            "label": "GRAIN_DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -4,
            "max": -1,
            "label": "GRAIN_DEBLOCK_BETA_OFFSET",
        },
        "qcomp": {
            "min": 0.72,
            "max": 0.88,
            "label": "GRAIN_CURVE_COMPRESSION",
        },
        "nr_inter": {
            "min": 0,
            "max": 200,
            "label": "INTER_FRAME_NOISE_REDUCTION",
        },
        "bitrate_plateau_threshold": 0.035,
    },
    "DV_STREAM_HYBRID_HDR_720": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 140,
            "label": "WEB_LOOKAHEAD_WINDOW_CAP",
        },
        "psy_rd": {
            "min": 1.0,
            "max": 2.5,
            "label": "WEB_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 1.0,
            "max": 6.0,
            "label": "WEB_TEXTURE_ENERGY_ANCHOR",
        },
        "aq_strength": {
            "min": 0.6,
            "max": 1.3,
            "label": "WEB_DARK_GRADIENT_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -5,
            "max": 0,
            "label": "BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -5,
            "max": 0,
            "label": "RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -3,
            "max": 0,
            "label": "WEB_DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -3,
            "max": 0,
            "label": "WEB_DEBLOCK_BETA_OFFSET",
        },
        "qcomp": {
            "min": 0.65,
            "max": 0.80,
            "label": "WEB_CURVE_COMPRESSION",
        },
        "nr_inter": {
            "min": 0,
            "max": 150,
            "label": "WEB_INTER_FRAME_NOISE_REDUCTION",
        },
        "bitrate_plateau_threshold": 0.020,
    },
    "ANIME_MODERN_DIGITAL_720": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 160,
            "label": "ANIME_LOOKAHEAD_WINDOW_CAP",
        },
        "psy_rd": {
            "min": 1.0,
            "max": 2.5,
            "label": "LINE_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 1.2,
            "max": 10.0,
            "label": "GRADIENT_TEXTURE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.6,
            "max": 1.4,
            "label": "EDGE_DARK_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -5,
            "max": 0,
            "label": "BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -5,
            "max": 0,
            "label": "RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -4,
            "max": -1,
            "label": "LINE_DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -4,
            "max": 0,
            "label": "GRADIENT_DEBLOCK_BETA_OFFSET",
        },
        "bframes": {
            "min": 4,
            "max": 16,
            "label": "MAX_CONSECUTIVE_BFRAMES",
        },
        "qcomp": {
            "min": 0.65,
            "max": 0.80,
            "label": "SCENE_CURVE_COMPRESSION",
        },
        "bitrate_plateau_threshold": 0.020,
    },
    "ANIME_VINTAGE_DARK_720": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 160,
            "label": "VINTAGE_LOOKAHEAD_WINDOW_CAP",
        },
        "psy_rd": {
            "min": 1.0,
            "max": 2.5,
            "label": "VINTAGE_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 1.2,
            "max": 8.0,
            "label": "VINTAGE_TEXTURE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.8,
            "max": 1.6,
            "label": "SHADOW_DARK_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -6,
            "max": -1,
            "label": "BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -6,
            "max": -1,
            "label": "RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -3,
            "max": -1,
            "label": "CEL_DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -3,
            "max": 0,
            "label": "DARK_GRADIENT_DEBLOCK_BETA_OFFSET",
        },
        "bframes": {
            "min": 4,
            "max": 16,
            "label": "VINTAGE_MAX_CONSECUTIVE_BFRAMES",
        },
        "nr_inter": {
            "min": 0,
            "max": 250,
            "label": "VINTAGE_INTER_FRAME_NOISE_REDUCTION",
        },
        "qcomp": {
            "min": 0.70,
            "max": 0.85,
            "label": "GRAIN_CURVE_COMPRESSION",
        },
        "bitrate_plateau_threshold": 0.030,
    },
    "DVD_ANIME_480": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 160,
            "label": "DVD_LOOKAHEAD_WINDOW_CAP",
        },
        "psy_rd": {
            "min": 1.0,
            "max": 2.5,
            "label": "DVD_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 1.0,
            "max": 6.0,
            "label": "DVD_TEXTURE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.6,
            "max": 1.3,
            "label": "DVD_DARK_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -5,
            "max": 0,
            "label": "DVD_BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -5,
            "max": 0,
            "label": "DVD_RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -3,
            "max": -1,
            "label": "DVD_DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -3,
            "max": 0,
            "label": "DVD_DEBLOCK_BETA_OFFSET",
        },
        "bframes": {
            "min": 4,
            "max": 16,
            "label": "DVD_MAX_CONSECUTIVE_BFRAMES",
        },
        "qcomp": {
            "min": 0.65,
            "max": 0.80,
            "label": "DVD_CURVE_COMPRESSION",
        },
        "nr_inter": {
            "min": 0,
            "max": 200,
            "label": "DVD_INTER_FRAME_NOISE_REDUCTION",
        },
        "bitrate_plateau_threshold": 0.025,
    },
    "CGI_HYBRID_720": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 160,
            "label": "CGI_LOOKAHEAD_WINDOW_CAP",
        },
        "ipratio": {
            "min": 1.1,
            "max": 1.5,
            "label": "IP_QUANTIZER_RATIO",
        },
        "psy_rd": {
            "min": 1.0,
            "max": 2.5,
            "label": "CGI_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 1.2,
            "max": 8.0,
            "label": "CGI_TEXTURE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.6,
            "max": 1.3,
            "label": "CGI_VARIANCE_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -5,
            "max": 0,
            "label": "CGI_BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -5,
            "max": 0,
            "label": "CGI_RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -3,
            "max": 0,
            "label": "CGI_DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -3,
            "max": 0,
            "label": "CGI_DEBLOCK_BETA_OFFSET",
        },
        "bframes": {
            "min": 6,
            "max": 16,
            "label": "CGI_MAX_CONSECUTIVE_BFRAMES",
        },
        "qcomp": {
            "min": 0.68,
            "max": 0.82,
            "label": "CGI_CURVE_COMPRESSION",
        },
        "bitrate_plateau_threshold": 0.020,
    },
    "ANIME_WEB_720": {
        "crf": {
            "min": 10.0,
            "max": 15.9,
            "label": "ARCHIVAL_QP_TARGET_RANGE",
        },
        "rc_lookahead": {
            "min": 40,
            "max": 160,
            "label": "WEB_LOOKAHEAD_WINDOW_CAP",
        },
        "psy_rd": {
            "min": 1.0,
            "max": 2.5,
            "label": "WEB_DETAIL_WEIGHT",
        },
        "psy_rdoq": {
            "min": 1.2,
            "max": 8.0,
            "label": "WEB_TEXTURE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.6,
            "max": 1.4,
            "label": "WEB_DARK_AQ_BIAS",
        },
        "cbqpoffs": {
            "min": -5,
            "max": 0,
            "label": "WEB_BLUE_CHROMA_QP_OFFSET",
        },
        "crqpoffs": {
            "min": -5,
            "max": 0,
            "label": "WEB_RED_CHROMA_QP_OFFSET",
        },
        "deblock_alpha": {
            "min": -3,
            "max": -1,
            "label": "WEB_DEBLOCK_ALPHA_OFFSET",
        },
        "deblock_beta": {
            "min": -3,
            "max": 0,
            "label": "WEB_DEBLOCK_BETA_OFFSET",
        },
        "bframes": {
            "min": 4,
            "max": 16,
            "label": "WEB_MAX_CONSECUTIVE_BFRAMES",
        },
        "qcomp": {
            "min": 0.65,
            "max": 0.80,
            "label": "WEB_CURVE_COMPRESSION",
        },
        "bitrate_plateau_threshold": 0.022,
    },
}
