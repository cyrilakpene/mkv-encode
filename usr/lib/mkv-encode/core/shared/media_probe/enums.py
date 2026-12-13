from enum import Enum, auto


# FORENSIC SUBSYSTEM: PROBE SCOPE ENUMERATION REGISTRY
# This utility defines the forensic depth enumeration levels used to configure
# targeted media interrogation scopes during containerized asset inspection.
# [>] EXECUTING PROBE SCOPE ENUM DEFINITION
class ProbeScope(Enum):
    """
    ARCHITECTURAL REGISTRY: FORENSIC DEPTH DEFINITIONS
    """

    # ALL STREAMS INSPECTION SCOPE
    # Inspects all available media streams (video, audio, subtitles, and attachments).
    ALL = auto()

    # VIDEO STREAM INSPECTION SCOPE
    # Isolates forensic inspection primarily to video streams and format parameters.
    VIDEO = auto()

    # AUDIO STREAM INSPECTION SCOPE
    # Isolates forensic inspection primarily to audio track channels and metadata.
    AUDIO = auto()

    # SUBTITLE STREAM INSPECTION SCOPE
    # Isolates forensic inspection primarily to subtitle tracks and character encodings.
    SUBTITLE = auto()

    # ATTACHMENT STREAM INSPECTION SCOPE
    # Isolates forensic inspection primarily to embedded font and file attachments.
    ATTACHMENT = auto()

    # FAST LIGHTWEIGHT INSPECTION SCOPE
    # Performs a lightweight, accelerated inspection skipping heavy forensic analysis.
    FAST = auto()
