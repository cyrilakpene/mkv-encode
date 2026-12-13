from typing import Any

from .mappings import CHROMA_MAPPING  # type: ignore[import-not-found]
from .parser import parse_temporal_dna, parse_fps, resolve_bit_depth, get_tag_value  # type: ignore[import-not-found]


# VIDEO FORENSICS SUBSYSTEM: VIDEO STREAM METRICS & COLORIMETRY PARSING
# This utility isolates and computes deep video metrics, colorimetry, aspect ratios,
# bits-per-pixel (BPP) coefficients, and high dynamic range (HDR/Dolby Vision) side-data parameters.
# [>] EXECUTING VIDEO STREAM PARSING & METRICS COMPUTATION
def parse_video_stream(
    v_stream: dict[str, Any], format_payload: dict[str, Any]
) -> dict[str, Any]:
    """
    Isolates and computes deep video metrics, colorimetry, aspect ratios, and BPP.

    Args:
        v_stream (dict[str, Any]): The raw video stream dictionary extracted from ffprobe.
        format_payload (dict[str, Any]): The container format payload dictionary containing container-level metadata.

    Returns:
        dict[str, Any]: A dictionary containing comprehensive parsed video parameters including dimensions,
        aspect ratios, frame rates, colorimetry, bit depth, BPP, and HDR metadata flags.
    """
    # ASPECT RATIOS NORMALIZATION
    # Extracts sample and display aspect ratios, correcting any invalid zero denominators to 1:1.
    sar_raw: str = v_stream.get("sample_aspect_ratio") or "1:1"
    dar_raw: str = v_stream.get("display_aspect_ratio") or "1:1"
    if sar_raw == "0:1":
        sar_raw = "1:1"
    if dar_raw == "0:1":
        dar_raw = "1:1"

    # PIXEL FORMAT & COLORIMETRY RESOLUTION
    # Resolves pixel format, chroma subsampling ratios, bit depth, and color primaries.
    pix_fmt: str = v_stream.get("pix_fmt", "unknown")
    chroma_ratio: str = CHROMA_MAPPING.get(pix_fmt, "unknown")
    raw_bits: int = int(v_stream.get("bits_per_raw_sample") or 0)
    bit_depth = resolve_bit_depth(pix_fmt, raw_bits)
    color_primaries: str = v_stream.get("color_primaries", "bt709")

    # BITRATE & DURATION EXTRACTION
    # Determines video bitrate and duration across stream tags (including language-suffixed keys),
    # stream metadata, or container format fallbacks.
    tags: dict[str, Any] = v_stream.get("tags", {})
    v_bitrate: int = int(
        get_tag_value(tags, "BPS")
        or v_stream.get("bit_rate")
        or format_payload.get("bit_rate")
        or 0
    )
    v_duration = parse_temporal_dna(
        get_tag_value(tags, "DURATION")
        or v_stream.get("duration")
        or format_payload.get("duration")
    )

    # DIMENSIONS & FRAME RATE PARSING
    # Extracts video width, height, and resolves numeric frame rate values.
    v_width: int = int(v_stream.get("width", 0))
    v_height: int = int(v_stream.get("height", 0))
    raw_fps = v_stream.get("r_frame_rate", "0/1")
    v_fps = parse_fps(raw_fps, tags, v_duration)

    # BITS PER PIXEL (BPP) CALCULATION
    # Computes the bits-per-pixel-per-frame coefficient if spatial and temporal dimensions are valid.
    bpp: float = 0.0
    if v_width > 0 and v_height > 0 and v_fps > 0 and v_bitrate > 0:
        bpp = v_bitrate / (v_width * v_height * v_fps)

    # HDR & DOLBY VISION SIDE-DATA INSPECTION
    # Scans side-data payloads for Dolby Vision configuration records, HDR10+, and mastering display metadata.
    side_data: list[dict[str, Any]] = v_stream.get("side_data_list", [])
    dovi_metadata: dict[str, Any] = next(
        (
            s
            for s in side_data
            if s.get("side_data_type") == "DOVI configuration record"
        ),
        dict[str, Any](),
    )
    dovi_profile: str | None = dovi_metadata.get("dv_profile")

    # VIDEO VITALS MANIFEST RETURN
    # Assembles and returns the dictionary containing all calculated video metrics and flags.
    return {
        "width": v_width,
        "height": v_height,
        "sar": sar_raw,
        "dar": dar_raw,
        "is_anamorphic": sar_raw != "1:1",
        "fps": v_fps,
        "r_frame_rate": raw_fps,
        "avg_frame_rate": v_stream.get("avg_frame_rate"),
        "duration": v_duration,
        "is_interlaced": v_stream.get("field_order", "progressive") != "progressive",
        "codec": v_stream.get("codec_name"),
        "pix_fmt": pix_fmt,
        "bit_depth": bit_depth,
        "chroma_subsampling": chroma_ratio,
        "bits_pixel_frame": bpp,
        "color_primaries": color_primaries,
        "dovi_profile": dovi_profile,
        "is_hdr10_plus": any(
            "HDR10+" in str(s.get("side_data_type", "")) for s in side_data
        ),
        "is_hdr": any(
            "Mastering display" in str(s.get("side_data_type", "")) for s in side_data
        ),
    }
