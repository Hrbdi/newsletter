"""
Logging utilities for The Strategic Review.

Provides a consistent logging setup for local development and automated
GitHub Actions runs.

The logging system supports:

- console logging;
- optional file logging;
- configurable log levels;
- timestamps;
- module names;
- exception tracebacks;
- avoiding duplicate handlers when setup is called more than once.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_LOG_LEVEL = "INFO"

DEFAULT_LOG_FORMAT = (
    "%(asctime)s | "
    "%(levelname)s | "
    "%(name)s | "
    "%(message)s"
)

DEFAULT_DATE_FORMAT = (
    "%Y-%m-%d %H:%M:%S"
)

LOGGER_NAME = "strategic_review"


# ---------------------------------------------------------------------------
# Environment helpers
# ---------------------------------------------------------------------------

def get_log_level(
    value: str | None = None,
) -> int:
    """
    Convert a textual log level into a logging module constant.

    Falls back to INFO when an invalid value is supplied.
    """

    level_name = (
        value
        or os.getenv(
            "LOG_LEVEL",
            DEFAULT_LOG_LEVEL,
        )
    ).upper().strip()

    level = getattr(
        logging,
        level_name,
        None,
    )

    if isinstance(
        level,
        int,
    ):
        return level

    return logging.INFO


# ---------------------------------------------------------------------------
# Formatter
# ---------------------------------------------------------------------------

def create_formatter() -> logging.Formatter:
    """
    Create the standard Strategic Review formatter.
    """

    return logging.Formatter(
        fmt=DEFAULT_LOG_FORMAT,
        datefmt=DEFAULT_DATE_FORMAT,
    )


# ---------------------------------------------------------------------------
# Handler creation
# ---------------------------------------------------------------------------

def create_console_handler(
    level: int | None = None,
) -> logging.StreamHandler:
    """
    Create a console handler.

    Console output is important for GitHub Actions because workflow logs
    are the primary way to diagnose failed weekly runs.
    """

    handler = logging.StreamHandler(
        sys.stdout
    )

    handler.setLevel(
        level
        if level is not None
        else logging.INFO
    )

    handler.setFormatter(
        create_formatter()
    )

    return handler


def create_file_handler(
    path: str | Path,
    level: int | None = None,
) -> logging.FileHandler:
    """
    Create a file handler.

    Parent directories are created automatically.
    """

    path = Path(
        path
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    handler = logging.FileHandler(
        path,
        encoding="utf-8",
    )

    handler.setLevel(
        level
        if level is not None
        else logging.INFO
    )

    handler.setFormatter(
        create_formatter()
    )

    return handler


# ---------------------------------------------------------------------------
# Logger configuration
# ---------------------------------------------------------------------------

def configure_logging(
    level: str | int | None = None,
    log_file: str | Path | None = None,
    force: bool = False,
) -> logging.Logger:
    """
    Configure the main Strategic Review logger.

    Parameters
    ----------
    level:
        Log level such as DEBUG, INFO, WARNING or ERROR.

    log_file:
        Optional path for persistent logs.

    force:
        If True, existing handlers are removed before configuration.

    Returns
    -------
    logging.Logger
        Configured root Strategic Review logger.
    """

    logger = logging.getLogger(
        LOGGER_NAME
    )

    if isinstance(
        level,
        str,
    ):

        numeric_level = get_log_level(
            level
        )

    elif isinstance(
        level,
        int,
    ):

        numeric_level = level

    else:

        numeric_level = get_log_level()

    logger.setLevel(
        numeric_level
    )

    logger.propagate = False

    if force:

        for handler in list(
            logger.handlers
        ):

            logger.removeHandler(
                handler
            )

            try:

                handler.close()

            except Exception:
                pass

    # Avoid adding duplicate console handlers if the function is called
    # multiple times during testing or application startup.
    has_console_handler = any(
        isinstance(
            handler,
            logging.StreamHandler,
        )
        and not isinstance(
            handler,
            logging.FileHandler,
        )
        for handler
        in logger.handlers
    )

    if not has_console_handler:

        logger.addHandler(
            create_console_handler(
                numeric_level
            )
        )

    if log_file:

        resolved_path = Path(
            log_file
        ).resolve()

        has_matching_file_handler = any(
            isinstance(
                handler,
                logging.FileHandler,
            )
            and Path(
                handler.baseFilename
            ).resolve()
            == resolved_path
            for handler
            in logger.handlers
        )

        if not has_matching_file_handler:

            logger.addHandler(
                create_file_handler(
                    resolved_path,
                    numeric_level,
                )
            )

    return logger


# ---------------------------------------------------------------------------
# Default logger
# ---------------------------------------------------------------------------

def get_logger(
    name: str | None = None,
) -> logging.Logger:
    """
    Return a logger belonging to the Strategic Review namespace.

    Examples
    --------
    get_logger()
        -> strategic_review

    get_logger("research")
        -> strategic_review.research
    """

    root_logger = logging.getLogger(
        LOGGER_NAME
    )

    if not root_logger.handlers:

        configure_logging()

    if not name:

        return root_logger

    cleaned_name = str(
        name
    ).strip()

    if not cleaned_name:

        return root_logger

    if cleaned_name.startswith(
        LOGGER_NAME + "."
    ):

        return logging.getLogger(
            cleaned_name
        )

    return logging.getLogger(
        f"{LOGGER_NAME}.{cleaned_name}"
    )


# ---------------------------------------------------------------------------
# Pipeline logging helpers
# ---------------------------------------------------------------------------

def log_pipeline_start(
    logger: logging.Logger,
    run_id: str | None = None,
) -> None:
    """
    Log the beginning of a newsletter generation run.
    """

    if run_id:

        logger.info(
            "Starting Strategic Review pipeline | run_id=%s",
            run_id,
        )

    else:

        logger.info(
            "Starting Strategic Review pipeline"
        )


def log_pipeline_complete(
    logger: logging.Logger,
    duration_seconds: float | None = None,
) -> None:
    """
    Log successful pipeline completion.
    """

    if duration_seconds is not None:

        logger.info(
            (
                "Strategic Review pipeline "
                "completed successfully | "
                "duration=%.2fs"
            ),
            duration_seconds,
        )

    else:

        logger.info(
            "Strategic Review pipeline completed successfully"
        )


def log_pipeline_failure(
    logger: logging.Logger,
    error: Exception,
) -> None:
    """
    Log a pipeline failure including its traceback.
    """

    logger.exception(
        "Strategic Review pipeline failed: %s",
        error,
    )


# ---------------------------------------------------------------------------
# Research logging helpers
# ---------------------------------------------------------------------------

def log_source_collection(
    logger: logging.Logger,
    source: str,
    article_count: int,
) -> None:
    """
    Log the number of articles collected from a source.
    """

    logger.info(
        "Collected %d articles from %s",
        article_count,
        source,
    )


def log_source_failure(
    logger: logging.Logger,
    source: str,
    error: Exception,
) -> None:
    """
    Log a source collection failure.

    Individual source failures should generally not terminate the entire
    newsletter pipeline because the system is designed to use multiple
    sources.
    """

    logger.warning(
        "Failed to collect from %s: %s",
        source,
        error,
    )


# ---------------------------------------------------------------------------
# AI logging helpers
# ---------------------------------------------------------------------------

def log_ai_request(
    logger: logging.Logger,
    operation: str,
) -> None:
    """
    Log the beginning of an AI operation.

    API keys and prompt contents must never be logged here.
    """

    logger.info(
        "Starting AI operation: %s",
        operation,
    )


def log_ai_complete(
    logger: logging.Logger,
    operation: str,
) -> None:
    """
    Log successful completion of an AI operation.
    """

    logger.info(
        "Completed AI operation: %s",
        operation,
    )


def log_ai_failure(
    logger: logging.Logger,
    operation: str,
    error: Exception,
) -> None:
    """
    Log an AI operation failure.
    """

    logger.exception(
        "AI operation failed | operation=%s | error=%s",
        operation,
        error,
    )


# ---------------------------------------------------------------------------
# Email logging helpers
# ---------------------------------------------------------------------------

def log_email_send(
    logger: logging.Logger,
    recipient: str,
    subject: str,
) -> None:
    """
    Log an outgoing newsletter email.

    The recipient is logged for operational visibility. Credentials,
    passwords and API keys must never be included.
    """

    logger.info(
        "Sending newsletter email | recipient=%s | subject=%s",
        recipient,
        subject,
    )


def log_email_success(
    logger: logging.Logger,
    recipient: str,
) -> None:
    """
    Log successful email delivery submission.
    """

    logger.info(
        "Newsletter email sent successfully | recipient=%s",
        recipient,
    )


def log_email_failure(
    logger: logging.Logger,
    recipient: str,
    error: Exception,
) -> None:
    """
    Log an email delivery failure.
    """

    logger.exception(
        (
            "Newsletter email failed | "
            "recipient=%s | error=%s"
        ),
        recipient,
        error,
    )


# ---------------------------------------------------------------------------
# Utility logging helpers
# ---------------------------------------------------------------------------

def log_count(
    logger: logging.Logger,
    label: str,
    count: int,
) -> None:
    """
    Log a generic item count.
    """

    logger.info(
        "%s: %d",
        label,
        count,
    )


def log_warning(
    logger: logging.Logger,
    message: str,
    *args,
) -> None:
    """
    Convenience wrapper around logger.warning().
    """

    logger.warning(
        message,
        *args,
    )


def log_error(
    logger: logging.Logger,
    message: str,
    *args,
) -> None:
    """
    Convenience wrapper around logger.error().
    """

    logger.error(
        message,
        *args,
    )


# ---------------------------------------------------------------------------
# Module initialisation
# ---------------------------------------------------------------------------

logger = get_logger()


__all__ = [
    "DEFAULT_LOG_LEVEL",
    "DEFAULT_LOG_FORMAT",
    "DEFAULT_DATE_FORMAT",
    "LOGGER_NAME",
    "get_log_level",
    "create_formatter",
    "create_console_handler",
    "create_file_handler",
    "configure_logging",
    "get_logger",
    "log_pipeline_start",
    "log_pipeline_complete",
    "log_pipeline_failure",
    "log_source_collection",
    "log_source_failure",
    "log_ai_request",
    "log_ai_complete",
    "log_ai_failure",
    "log_email_send",
    "log_email_success",
    "log_email_failure",
    "log_count",
    "log_warning",
    "log_error",
    "logger",
]