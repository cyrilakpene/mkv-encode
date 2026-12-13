from typing import Any
from dataclasses import dataclass, field


# PIPELINE SUBSYSTEM: RUNTIME PIPELINE CONFIGURATION DATACLASS
# This utility holds runtime configuration rules, naming templates,
# and execution verbosity settings for pipeline orchestration.
# [>] EXECUTING PIPELINE CONFIG DATACLASS DEFINITION
@dataclass
class PipelineConfig:
    """Holds runtime configuration rules and templates."""

    # TEMPLATES MAPPING
    # Dictionary mapping template identifiers to their respective string formatting patterns.
    templates: dict[str, str] = field(default_factory=lambda: dict[str, str]())

    # CONFIGURATION RULES OBJECT
    # Optional rules module or configuration container holding operational parameters and naming conventions.
    rules: Any = None

    # SILENT EXECUTION FLAG
    # Boolean flag controlling whether operational status reports are suppressed during pipeline runs.
    silent: bool = True


# METADATA SUBSYSTEM: SOURCE METADATA DATACLASS
# This utility represents the standardized attributes of the media asset,
# encapsulating type classification, title, release year, season, episode, and extended metadata.
# [>] EXECUTING SOURCE METADATA DATACLASS DEFINITION
@dataclass
class SourceMetadata:
    """Represents the standardized attributes of the media asset."""

    # MEDIA TYPE CLASSIFICATION
    # The classification type of the media asset (e.g., series, movie, short, unknown).
    type: str = "unknown"

    # ASSET TITLE STRING
    # The primary display title of the media asset.
    title: str | None = None

    # RELEASE YEAR INTEGER
    # The official release year or broadcast year of the media asset.
    year: int | None = None

    # SEASON NUMBER INTEGER
    # The season index number for episodic media, defaulting to zero for non-episodic assets.
    season: int = 0

    # EPISODE NUMBER INTEGER
    # The episode index number within the season for episodic media.
    episode: int | None = None

    # EXTENDED METADATA DICTIONARY
    # Dictionary containing auxiliary key-value metadata and custom attributes.
    metadata: dict[str, Any] = field(default_factory=dict[str, Any])
