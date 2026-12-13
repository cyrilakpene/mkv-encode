from typing import Any

FFMPEG_RE_EXTRACTION: dict[str, dict[str, Any]] = {
    "source_video_stream_data": {
        "regex": r"Input\s+#0.*?Stream\s+#0:0.*?Video:\s*(\w+).*?,\s*([\w\d]+)\(([^)]+)\),\s*(\d+x\d+).*?(\d+(?:\.\d+)?) fps",
        "group": (1, 2, 3, 4, 5),
        "strict": True,
    },
    "source_encoder_info": {
        "regex": r"Input\s+#0.*?Video:.*?encoder\s+:\s+Lavc([\d\.]+)\s+([\w\d]+)",
        "group": (1, 2),
        "default": ["unknown", "unknown"],
    },
    "source_bps_raw": {
        "regex": r"Input\s+#0.*?Video:.*?BPS\s+:\s+(\d+)",
        "group": 1,
        "strict": True,
    },
    "source_duration_raw": {
        "regex": r"Input\s+#0.*?Video:.*?DURATION\s+:\s+(\d{2}:\d{2}:\d{2}\.\d+)",
        "group": 1,
        "strict": True,
    },
    "source_frame_count": {
        "regex": r"Input\s+#0.*?Video:.*?\n\s*NUMBER_OF_FRAMES\s*:\s*(\d+)",
        "group": 1,
        "strict": True,
    },
    "source_total_bytes": {
        "regex": r"Input\s+#0.*?Video:.*?NUMBER_OF_BYTES\s+:\s+(\d+)",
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
        "regex": r"x265\s+\[info\]:\s+tools:\s+(.*?)\s+rd=(\d+)\s+psy-rd=([\d\.]+)\s+rdoq=(\d+)\s+psy-rdoq=([\d\.]+)",
        "group": (1, 2, 3, 4, 5),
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
        "regex": r"Output\s+#0.*?Stream\s+#0:0.*?Video:\s*(\w+).*?,\s*([\w\d]+)\(([^)]+)\),\s*(\d+x\d+).*?(\d+(?:\.\d+)?) fps",
        "group": (1, 2, 3, 4, 5),
        "strict": True,
    },
    "preview_encoder_info": {
        "regex": r"Output\s+#0.*?Video:.*?encoder\s+:\s+Lavc([\d\.]+)\s+([\w\d]+)",
        "group": (1, 2),
        "default": ["unknown", "unknown"],
    },
    "preview_bps_raw": {
        "regex": r"Output\s+#0.*?Video:.*?BPS\s+:\s+(\d+)",
        "group": 1,
    },
    "preview_duration_raw": {
        "regex": r"Output\s+#0.*?Video:.*?DURATION\s+:\s+(\d{2}:\d{2}:\d{2}\.\d+)",
        "group": 1,
    },
    "preview_frame_count": {
        "regex": r"Output\s+#0.*?Video:.*?\n\s*NUMBER_OF_FRAMES\s*:\s*(\d+)",
        "group": 1,
    },
    "preview_total_bytes": {
        "regex": r"Output\s+#0.*?Video:.*?NUMBER_OF_BYTES\s+:\s+(\d+)",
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
    "deblock_alpha": ("deblocking_filter", 2),
    "deblock_beta": ("deblocking_filter", 3),
    "sao": ("deblocking_filter", 2),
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
    "MODERN_DIGITAL_HDR_TO_SDR": {
        "psy_rd": {
            "min": 1.0,
            "max": 3.0,
            "label": "TEXTURE_ACUITY_RESERVATION",
        },
        "psy_rdoq": {
            "min": 1.0,
            "max": 6.0,
            "label": "QUANTIZATION_LATTICE_STABILITY",
        },
        "aq_strength": {
            "min": 0.5,
            "max": 1.5,
            "label": "LUMA_DISTRIBUTION_BIAS",
        },
        "cbqpoffs": {
            "min": -6,
            "max": 0,
            "label": "BT709_BLUE_SATURATION_GUARD",
        },
        "crqpoffs": {
            "min": -6,
            "max": 0,
            "label": "BT709_RED_SATURATION_GUARD",
        },
        "deblock_alpha": {
            "min": -4,
            "max": 1,
            "label": "PRIMARY_EDGE_PRESERVATION",
        },
        "deblock_beta": {"min": -4, "max": 1, "label": "TEXTURE_THRESHOLD_CONTROL"},
        "qcomp": {
            "min": 0.60,
            "max": 0.80,
            "label": "SPECULAR_HIGHLIGHT_BUFFER",
        },
        "bitrate_plateau_threshold": 0.015,
    },
    "DV_VINTAGE_FILM_HDR_TO_SDR": {
        "psy_rd": {
            "min": 1.5,
            "max": 3.5,
            "label": "GRAIN_ACUITY_RESERVATION",
        },
        "psy_rdoq": {
            "min": 1.0,
            "max": 10.0,
            "label": "GRAIN_LATTICE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.8,
            "max": 1.6,
            "label": "FILM_STOCK_TEXTURE_BIAS",
        },
        "cbqpoffs": {
            "min": -6,
            "max": -1,
            "label": "PHOTOCHEMICAL_BLUE_PROTECTION",
        },
        "crqpoffs": {
            "min": -6,
            "max": -1,
            "label": "PHOTOCHEMICAL_RED_PROTECTION",
        },
        "deblock_alpha": {
            "min": -4,
            "max": -1,
            "label": "GRAIN_SHARPEN_BIAS",
        },
        "deblock_beta": {"min": -4, "max": -1, "label": "GRAIN_THRESHOLD_CONTROL"},
        "qcomp": {
            "min": 0.70,
            "max": 0.85,
            "label": "ENTROPY_BUFFER_FLEX",
        },
        "nr_inter": {
            "min": 0,
            "max": 800,
            "label": "GRAIN_TAX_NEGOTIATOR",
        },
        "bitrate_plateau_threshold": 0.025,
    },
    "DV_STREAM_HYBRID_HDR_TO_SDR": {
        "psy_rd": {
            "min": 0.5,
            "max": 2.0,
            "label": "ARTIFACT_TRANSPARENCY_FILTER",
        },
        "psy_rdoq": {
            "min": 0.5,
            "max": 5.0,
            "label": "QUANTIZATION_PRECISION_ANCHOR",
        },
        "aq_strength": {
            "min": 0.4,
            "max": 1.2,
            "label": "STREAM_DE_BANDING_BIAS",
        },
        "cbqpoffs": {
            "min": -4,
            "max": 0,
            "label": "STREAM_CHROMA_RECOVERY",
        },
        "crqpoffs": {"min": -4, "max": 0, "label": "STREAM_CHROMA_RECOVERY"},
        "deblock_alpha": {
            "min": -2,
            "max": 1,
            "label": "RECONSTRUCTIVE_SMOOTHING",
        },
        "deblock_beta": {"min": -2, "max": 1, "label": "BLOCK_THRESHOLD_REPAIR"},
        "qcomp": {
            "min": 0.55,
            "max": 0.70,
            "label": "STREAM_FLICKER_SUPPRESSION",
        },
        "nr_inter": {
            "min": 0,
            "max": 500,
            "label": "STREAM_REPAIR_STABILIZATION",
        },
        "bitrate_plateau_threshold": 0.010,
    },
    "ANIME_MODERN_DIGITAL": {
        "psy_rd": {
            "min": 0.4,
            "max": 2.5,
            "label": "LINE_ACUITY_RESERVATION",
        },
        "psy_rdoq": {
            "min": 1.0,
            "max": 10.0,
            "label": "GRADIENT_LATTICE_ANCHOR",
        },
        "aq_strength": {
            "min": 0.4,
            "max": 1.3,
            "label": "INK_WORK_DISTRIBUTION",
        },
        "cbqpoffs": {
            "min": -4,
            "max": 0,
            "label": "ANIME_CHROMA_GUARD",
        },
        "crqpoffs": {"min": -4, "max": 0, "label": "ANIME_CHROMA_GUARD"},
        "deblock_alpha": {
            "min": -4,
            "max": 0,
            "label": "LINE_ART_ACUITY",
        },
        "deblock_beta": {"min": -4, "max": 0, "label": "FLAT_TEXTURE_RESERVATION"},
        "bframes": {
            "min": 4,
            "max": 16,
            "label": "TEMPORAL_EFFICIENCY_GAUGE",
        },
        "qcomp": {
            "min": 0.55,
            "max": 0.75,
            "label": "SCENE_ENERGY_BUFFER",
        },
        "bitrate_plateau_threshold": 0.006,
    },
    "ANIME_VINTAGE_DARK": {
        "psy_rd": {
            "min": 0.4,
            "max": 2.0,
            "label": "GRAIN_TEXTURE_RESERVATION",
        },
        "psy_rdoq": {
            "min": 0.5,
            "max": 6.0,
            "label": "TEMPORAL_GRAIN_ANCHOR",
        },
        "aq_strength": {
            "min": 0.8,
            "max": 1.6,
            "label": "SHADOW_LUMA_RECOVERY",
        },
        "cbqpoffs": {
            "min": -6,
            "max": -1,
            "label": "CHROMA_NOISE_SUPPRESSION",
        },
        "crqpoffs": {"min": -6, "max": -1, "label": "CHROMA_NOISE_SUPPRESSION"},
        "deblock_alpha": {
            "min": -3,
            "max": 0,
            "label": "INK_LINE_INTEGRITY",
        },
        "deblock_beta": {
            "min": -3,
            "max": 1,
            "label": "MURKY_GRADIENT_STABILIZER",
        },
        "nr_inter": {
            "min": 0,
            "max": 1000,
            "label": "NOISE_TAX_NEGOTIATOR",
        },
        "qcomp": {
            "min": 0.65,
            "max": 0.85,
            "label": "GRAIN_FLEX_CURVE",
        },
        "bitrate_plateau_threshold": 0.018,
    },
    "CGI_HYBRID": {
        "psy_rd": {
            "min": 0.5,
            "max": 2.5,
            "label": "SIMULATED_TEXTURE_PRECISION",
        },
        "psy_rdoq": {
            "min": 1.0,
            "max": 6.0,
            "label": "SPECULAR_HIGHLIGHT_ANCHOR",
        },
        "aq_strength": {
            "min": 0.4,
            "max": 1.1,
            "label": "VOLUMETRIC_GRADIENT_PROTECTION",
        },
        "cbqpoffs": {
            "min": -4,
            "max": 0,
            "label": "ATMOSPHERIC_SCATTERING_GUARD",
        },
        "crqpoffs": {
            "min": -4,
            "max": 0,
            "label": "ORGANIC_SUBSURFACE_STABILITY",
        },
        "deblock_alpha": {
            "min": -3,
            "max": 1,
            "label": "SHADOW_DITHER_RESERVATION",
        },
        "deblock_beta": {
            "min": -3,
            "max": 1,
            "label": "GRADIENT_SMOOTHING_CONTROL",
        },
        "bframes": {
            "min": 6,
            "max": 16,
            "label": "TEMPORAL_VECTOR_EFFICIENCY",
        },
        "qcomp": {
            "min": 0.60,
            "max": 0.75,
            "label": "LIGHTING_DRIFT_BUFFER",
        },
        "bitrate_plateau_threshold": 0.010,
    },
}
