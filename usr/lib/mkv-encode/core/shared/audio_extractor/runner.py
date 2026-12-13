from typing import Any

from .constants import run_secure_cmd  # type: ignore[import-not-found]


# AUDIO PROCESSING SUBSYSTEM: AUDIO TASK EXECUTION & SECURE GATEWAY DELEGATION
# This utility delegates audio command vectors to the secure system gateway with a watchdog timeout
# and output capture enabled.
# [>] EXECUTING AUDIO TASK EXECUTION
def execute_audio_task(context: Any, cmd: list[str], timeout: int = 300) -> Any:
    """
    Delegates the command vector to the secure system gateway with a watchdog timeout.

    Args:
        context (Any): The execution context or configuration object required by the secure gateway.
        cmd (list[str]): The audio command argument list to execute.
        timeout (int): The watchdog timeout in seconds. Defaults to 300.

    Returns:
        Any: The result returned by the secure command execution wrapper.
    """
    # SECURE COMMAND DELEGATION & WATCHDOG TIMER
    # Delegates the audio command vector to the secure command runner with output capture and timeout constraints.
    return run_secure_cmd(
        ctx=context,
        cmd=cmd,
        capture_output=True,
        timeout=timeout,
        silent=True,
    )
