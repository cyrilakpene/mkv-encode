from typing import Literal, TypeAlias

from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.user_input import user_input  # type: ignore[import-not-found]
from security.runtime_pkg import context, log_path  # type: ignore[import-not-found]

# TYPE ALIAS: WORKFLOW STEP EXECUTION MODE
# Defines valid keyword literals for configuring how a workflow step runs.
StepMode: TypeAlias = Literal["interactive", "automatic", "batch"]
