from typing import Any

from .constants import run_secure_cmd  # type: ignore[import-not-found]


# SUBTITLE PROCESSING SUBSYSTEM: SUBTITLE TASK EXECUTION & SECURE GATEWAY DELEGATION
# This utility delegates subtitle command vectors to the secure system gateway with a watchdog timeout
# and output capture enabled.
# [>] EXECUTING SUBTITLE TASK EXECUTION
def execute_subtitle_task(
    context: dict[str, Any], cmd: list[str], timeout: int = 60
) -> Any:
    """
    Delegates the command vector to the secure system gateway with a watchdog timeout.

    Args:
        context (dict[str, Any]): The execution context dictionary required by the secure gateway.
        cmd (list[str]): The subtitle command argument list to execute.
        timeout (int): The watchdog timeout in seconds. Defaults to 60.

    Returns:
        Any: The result returned by the secure command execution wrapper.
    """
    # SECURE COMMAND DELEGATION & WATCHDOG TIMER
    # Delegates the subtitle command vector to the secure command runner with output capture and timeout constraints.
    return run_secure_cmd(
        ctx=context, cmd=cmd, capture_output=True, timeout=timeout, silent=True
    )
