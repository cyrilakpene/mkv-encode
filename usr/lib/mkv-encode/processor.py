import sys
from typing import Any

from interface.status_reporter import report_status, LogContext  # type: ignore[import-not-found]
from interface.user_input import UserCancelError  # type: ignore[import-not-found]
from interface.cli_router import create_cli_router  # type: ignore[import-not-found]
from security.runtime_pkg import log_path, context  # type: ignore[import-not-found]
from core.pipeline import run_pipeline  # type: ignore[import-not-found]


# RUNTIME ENTRY POINT & ORCHESTRATION ENGINE EXECUTION
# Serves as the primary execution wrapper for the mkv-encode framework.
# Establishes CLI configuration schemas, manages operational exceptions, and governs process lifecycle outcomes.
def main() -> None:
    """
    Main entry point for the CLI visualization subsystem. Sets up the top-level command routing schema,
    launches default interactive fallbacks, and handles top-level execution exceptions safely.
    """
    # TOP-LEVEL CLI CONFIGURATION SCHEMA DEFINITION
    # Declares metadata attributes, fallback interactive execution handlers, and program identity flags.
    cli_config: dict[str, Any] = {
        "name": "mkv-encode",
        "description": "mkv-encode orchestrator subsystem",
        "version": "1.1.0",
        "default_handler": run_pipeline,
    }
    try:
        # ROUTER INITIALIZATION & ARGUMENT DISPATCH
        # Builds the parser tree and executes bound argument/subcommand handlers or the default fallback interactive session.
        create_cli_router(cli_config)
    except (UserCancelError, KeyboardInterrupt):
        # OPERATOR INTERRUPT & GRACEFUL TERMINATION
        # Catches interactive cancellation signals gracefully, bypassing redundant error reports.
        return
    except Exception as err:
        # UNHANDLED SYSTEM EXCEPTION HANDLER
        # Logs fatal execution failures and exits process with non-zero status code.
        report_status(
            state="fail",
            message=f"{err}",
            context=LogContext(
                component="main",
                log_path=log_path,
                trace_id="main",
                actor=context.get("user"),
                exception=str(err),
                payload={
                    "app_name": cli_config["name"],
                    "version": cli_config["version"],
                    "error": "unhandled_exception",
                    "error_type": type(err).__name__,
                    "exit_code": 1,
                },
            ),
        )
        sys.exit(1)


# PROCESS INITIALIZATION BOOTSTRAPPER
# This guard verifies that the script is executing directly as an isolated module
# rather than being imported into an external namespace, establishing the initial
# environment setup before invoking the main workflow entry point.
if __name__ == "__main__":
    main()
