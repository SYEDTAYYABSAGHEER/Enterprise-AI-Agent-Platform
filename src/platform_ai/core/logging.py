import logging

import structlog


def configure_logging(level: str) -> None:
    """Write every log entry as one line of JSON."""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,  # adds the request ID
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[level]
        ),
    )
