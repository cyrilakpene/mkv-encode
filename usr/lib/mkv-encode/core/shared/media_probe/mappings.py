# VIDEO PROCESSING SUBSYSTEM: CHROMA SUBSAMPLING MAPPING TABLE
# This utility maps FFmpeg pixel format strings to their corresponding
# chroma subsampling ratios (4:2:0, 4:2:2, 4:4:4) for color analysis and normalization.
# [>] EXECUTING CHROMA MAPPING DEFINITION
CHROMA_MAPPING: dict[str, str] = {
    # 4:2:0 CHROMA SUBSAMPLING FORMATS
    # Maps standard and 10/12-bit planar/semi-planar 4:2:0 pixel formats.
    "yuv420p": "4:2:0",
    "yuv420p10le": "4:2:0",
    "yuv420p12le": "4:2:0",
    "p010le": "4:2:0",
    # 4:2:2 CHROMA SUBSAMPLING FORMATS
    # Maps standard and 10/12-bit planar 4:2:2 pixel formats.
    "yuv422p": "4:2:2",
    "yuv422p10le": "4:2:2",
    "yuv422p12le": "4:2:2",
    # 4:4:4 CHROMA SUBSAMPLING FORMATS
    # Maps standard and 10/12-bit planar 4:4:4 pixel formats.
    "yuv444p": "4:4:4",
    "yuv444p10le": "4:4:4",
    "yuv444p12le": "4:4:4",
}


# AUDIO PROCESSING SUBSYSTEM: SURROUND SOUND CHANNEL LAYOUT MAPPING TABLE
# This utility maps audio channel counts to standard industry surround sound layout descriptions.
# [>] EXECUTING SURROUND MAPPING DEFINITION
SURROUND_MAPPING: dict[int, str] = {
    # MONO CHANNEL LAYOUT
    # Maps 1 channel count to mono layout.
    1: "1.0",
    # STEREO CHANNEL LAYOUT
    # Maps 2 channel count to stereo layout.
    2: "2.0",
    # 5.1 SURROUND CHANNEL LAYOUT
    # Maps 6 channel count to 5.1 surround sound layout.
    6: "5.1",
    # 7.1 SURROUND CHANNEL LAYOUT
    # Maps 8 channel count to 7.1 surround sound layout.
    8: "7.1",
}


# SUBTITLE SUBSYSTEM: SUBTITLE TYPE MAPPING TABLE
# This utility maps subtitle codec names to their underlying rendering and processing categories (text vs bitmap).
# [>] EXECUTING SUBTITLE TYPE MAPPING DEFINITION
SUBTITLE_TYPE_MAPPING: dict[str, str] = {
    # TEXT-BASED SUBTITLE FORMATS
    # Maps text-based subtitle codecs (SubRip, Advanced SubStation Alpha, mov_text).
    "subrip": "text",
    "ass": "text",
    "mov_text": "text",
    # BITMAP-BASED SUBTITLE FORMATS
    # Maps image/bitmap-based presentation graphic and DVD subtitle codecs.
    "hdmv_pgs_subtitle": "bitmap",
    "dvd_subtitle": "bitmap",
}
