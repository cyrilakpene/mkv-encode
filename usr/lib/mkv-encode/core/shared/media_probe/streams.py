from typing import Any, Set

from .enums import ProbeScope  # type: ignore[import-not-found]
from .mappings import SURROUND_MAPPING, SUBTITLE_TYPE_MAPPING  # type: ignore[import-not-found]
from .parser import parse_temporal_dna, get_tag_value  # type: ignore[import-not-found]


# SYSTEM UTILITIES SUBSYSTEM: AUDIO STREAM EXTRACTION & PROBING
# This utility extracts and normalizes audio track telemetry from media stream metadata,
# evaluating codecs, channel layouts, bit-depths, sampling rates, and audio format flags.
# [>] EXECUTING AUDIO STREAM EXTRACTION
def extract_audio_streams(
    audio_tracks: list[dict[str, Any]], target_scopes: Set[ProbeScope]
) -> list[dict[str, Any]]:
    """
    Extracts and normalizes audio track telemetry based on active probe scopes.

    Args:
        audio_tracks (list[dict[str, Any]]): A list of raw audio track metadata dictionaries.
        target_scopes (Set[ProbeScope]): A set of active probe scope targets (e.g., ALL, AUDIO).

    Returns:
        list[dict[str, Any]]: A list of normalized and structured audio stream telemetry dictionaries.
    """
    # REGISTRY INITIALIZATION
    # Initializes an empty list to store the normalized audio stream registry.
    audio_registry: list[dict[str, Any]] = []

    # SCOPE EVALUATION & EXTRACTION
    # Checks if the target scopes include global collection or audio stream inspection.
    if not target_scopes.isdisjoint({ProbeScope.ALL, ProbeScope.AUDIO}):
        for s in audio_tracks:
            a_tags: dict[str, Any] = s.get("tags", {})
            a_long_name: str = s.get("codec_long_name", "").lower()
            channels: int = int(s.get("channels", 0))

            # AUDIO TRACK NORMALIZATION & MAPPING
            # Constructs a structured dictionary containing extracted indices, codecs, channels, layouts, and flags.
            audio_registry.append(
                {
                    "index": s.get("index"),
                    "codec": s.get("codec_name"),
                    "title": a_tags.get("title"),
                    "duration": parse_temporal_dna(
                        s.get("duration") or get_tag_value(a_tags, "DURATION")
                    ),
                    "channels": channels,
                    "layout": s.get("channel_layout")
                    or SURROUND_MAPPING.get(channels, f"{channels}.0"),
                    "sampling_rate": int(s.get("sample_rate", 0)),
                    "bit_depth": int(
                        s.get("bits_per_raw_sample") or s.get("bits_per_sample") or 0
                    ),
                    "bitrate": int(
                        get_tag_value(a_tags, "BPS") or s.get("bit_rate") or 0
                    ),
                    "compression_mode": (
                        "lossy"
                        if s.get("codec_name")
                        in ["aac", "ac3", "mp3", "opus", "eac3", "dca", "vorbis"]
                        else "lossless"
                    ),
                    "language": a_tags.get("language", "und"),
                    "is_dolby": any(x in a_long_name for x in ["dolby", "atsc a/52"]),
                    "is_dts": "dts" in a_long_name,
                }
            )

    # REGISTRY RETURN
    # Returns the populated audio stream registry.
    return audio_registry


# SYSTEM UTILITIES SUBSYSTEM: SUBTITLE STREAM EXTRACTION & PROBING
# This utility extracts and normalizes subtitle track telemetry from media stream metadata,
# evaluating formats, bitrates, compression modes, language tags, and disposition flags.
# [>] EXECUTING SUBTITLE STREAM EXTRACTION
def extract_subtitle_streams(
    subtitle_tracks: list[dict[str, Any]], target_scopes: Set[ProbeScope]
) -> list[dict[str, Any]]:
    """
    Extracts and normalizes subtitle track telemetry based on active probe scopes.

    Args:
        subtitle_tracks (list[dict[str, Any]]): A list of raw subtitle track metadata dictionaries.
        target_scopes (Set[ProbeScope]): A set of active probe scope targets (e.g., ALL, SUBTITLE).

    Returns:
        list[dict[str, Any]]: A list of normalized and structured subtitle stream telemetry dictionaries.
    """
    # REGISTRY INITIALIZATION
    # Initializes an empty list to store the normalized subtitle stream registry.
    subtitle_registry: list[dict[str, Any]] = []

    # SCOPE EVALUATION & EXTRACTION
    # Checks if the target scopes include global collection or subtitle stream inspection.
    if not target_scopes.isdisjoint({ProbeScope.ALL, ProbeScope.SUBTITLE}):
        for s in subtitle_tracks:
            s_tags: dict[str, Any] = s.get("tags", {})
            codec: str = s.get("codec_name", "")
            compression_mode = SUBTITLE_TYPE_MAPPING.get(codec, "unknown")

            # DYNAMIC BITRATE RESOLUTION & CONTAINER ARTIFACT FALLBACK
            # Attempts to parse and scale valid container bitrate telemetry (including language-suffixed keys)
            # for subtitles while rejecting sentinel caps (like 32767) and artifacts, falling back to a flat
            # average of 0.5 kb/s.
            raw_bps = int(get_tag_value(s_tags, "BPS") or s.get("bit_rate") or 0)
            if raw_bps > 0 and raw_bps != 32767 and raw_bps < 100000:
                bitrate = round(raw_bps / 1000, 3)
            else:
                bitrate = 0.5

            # SUBTITLE TRACK NORMALIZATION & MAPPING
            # Constructs a structured dictionary containing extracted indices, formats, bitrates, element counts, and flags.
            subtitle_registry.append(
                {
                    "index": s.get("index"),
                    "format": codec,
                    "bitrate": bitrate,
                    "frame_rate": s.get("avg_frame_rate"),
                    "count_of_elements": int(
                        s.get("nb_frames")
                        or get_tag_value(s_tags, "NUMBER_OF_FRAMES")
                        or 0
                    ),
                    "compression_mode": compression_mode,
                    "language": s_tags.get("language", "und").lower(),
                    "title": s_tags.get("title") or "N/A",
                    "is_forced": bool(s.get("disposition", {}).get("forced")),
                    "is_sdh": (
                        bool(s.get("disposition", {}).get("hearing_impaired"))
                        or "sdh" in (s_tags.get("title") or "").lower()
                    ),
                }
            )

    # REGISTRY RETURN
    # Returns the populated subtitle stream registry.
    return subtitle_registry


# SYSTEM UTILITIES SUBSYSTEM: ATTACHMENT STREAM EXTRACTION & PROBING
# This utility extracts and normalizes embedded attachment track telemetry from media stream metadata,
# mapping indices, filenames, mimetypes, and associated metadata tags.
# [>] EXECUTING ATTACHMENT STREAM EXTRACTION
def extract_attachment_streams(
    attachment_tracks: list[dict[str, Any]], target_scopes: Set[ProbeScope]
) -> list[dict[str, Any]]:
    """
    Extracts and normalizes attachment track telemetry based on active probe scopes.

    Args:
        attachment_tracks (list[dict[str, Any]]): A list of raw attachment track metadata dictionaries.
        target_scopes (Set[ProbeScope]): A set of active probe scope targets (e.g., ALL, ATTACHMENT).

    Returns:
        list[dict[str, Any]]: A list of normalized and structured attachment stream telemetry dictionaries.
    """
    # REGISTRY INITIALIZATION
    # Initializes an empty list to store the normalized attachment stream registry.
    attachment_registry: list[dict[str, Any]] = []

    # SCOPE EVALUATION & EXTRACTION
    # Checks if the target scopes include global collection or attachment stream inspection.
    if not target_scopes.isdisjoint({ProbeScope.ALL, ProbeScope.ATTACHMENT}):
        for s in attachment_tracks:
            # ATTACHMENT TRACK NORMALIZATION & MAPPING
            # Constructs a structured dictionary containing extracted indices, filenames, mimetypes, and tags.
            attachment_registry.append(
                {
                    "index": s.get("index"),
                    "filename": s.get("tags", {}).get("filename", f"atch_{s['index']}"),
                    "mimetype": s.get("codec_name"),
                    "tags": s.get("tags", {}),
                }
            )

    # REGISTRY RETURN
    # Returns the populated attachment stream registry.
    return attachment_registry