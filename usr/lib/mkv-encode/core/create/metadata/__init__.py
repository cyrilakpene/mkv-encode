from .stager import MetadataStager  # type: ignore[import-not-found]
from .models import PipelineConfig, SourceMetadata  # type: ignore[import-not-found]
from .uri import resolve_uri_pointer  # type: ignore[import-not-found]
from .merger import apply_deep_merge  # type: ignore[import-not-found]
from .registry import create_global_registry, DEFAULT_GLOBAL_REGISTRY  # type: ignore[import-not-found]

__all__ = [
    "MetadataStager",
    "PipelineConfig",
    "SourceMetadata",
    "resolve_uri_pointer",
    "apply_deep_merge",
    "create_global_registry",
    "DEFAULT_GLOBAL_REGISTRY",
]
