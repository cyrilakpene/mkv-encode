from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.output_interceptor import OutputInterceptor  # type: ignore[import-not-found]
from security.runtime_pkg import RuntimeContext, log_path  # type: ignore[import-not-found]
from security.executor import open_secure_session, interactive_monitor  # type: ignore[import-not-found]
from database.config_distiller import fetch_filtered  # type: ignore[import-not-found]
from core.constant.general import bins  # type: ignore[import-not-found]

runtime_context_3 = RuntimeContext(
    target_group="users",
    base_dir="~/.log/mkv-encode/telemetry",
    max_log_days=7,
    skip_security_checks=True,
).bootstrap()

telemetry_path = runtime_context_3.session_path

FORBIDDEN_VITALS: list[str] = [
    "#",
    "_",
    "version",
    "resolution",
    "codec",
    "bit_depth",
    "identity",
    "path",
    "status",
]

STRICT_BOOLEANS: list[str] = [
    "sao",
    "limit-sao",
    "cu-tree",
    "weightb",
    "weightp",
    "open-gop",
    "hrd",
    "ssim",
    "psnr",
    "wpp",
    "pmode",
    "pme",
    "asm",
    "rect",
    "amp",
    "high-tier",
    "b-pyramid",
    "hdr10",
    "repeat-headers",
    "info",
    "aud",
    "temporal-layers",
    "fades",
    "copy-pic",
    "field",
    "vui-timing-info",
    "vui-hrd-info",
]

VALUELESS_FLAGS: list[str] = [
    "hist-scenecut",
    "intra-refresh",
    "uhd-bd",
    "no-scenecut",
]
