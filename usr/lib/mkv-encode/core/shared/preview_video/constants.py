from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.output_interceptor import OutputInterceptor  # type: ignore[import-not-found]
from security.runtime_pkg import RuntimeContext, log_path  # type: ignore[import-not-found]
from security.executor import open_secure_session  # type: ignore[import-not-found]
from core.constant.general import bins  # type: ignore[import-not-found]

runtime_context_2 = RuntimeContext(
    target_group="users",
    base_dir="~/.log/mkv-encode/preview",
    max_log_days=7,
    skip_security_checks=True,
).bootstrap()

preview_log_path = runtime_context_2.session_path
