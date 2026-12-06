import logging
import sys

import structlog

_configured = False


def redact_sensitive_fields(_logger, _method_name, event_dict):
    sensitive_names = {"password", "token", "api_key", "authorization", "secret"}
    for key in list(event_dict):
        if key.lower() in sensitive_names:
            event_dict[key] = "***"
    return event_dict


def configure_logging() -> None:
    global _configured
    if _configured:
        return

    timestamper = structlog.processors.TimeStamper(fmt="iso", utc=True)
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        timestamper,
        redact_sensitive_fields,
    ]

    structlog.configure(
        processors=shared_processors + [
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.JSONRenderer(),
        ],
    )

    app_logger = logging.getLogger("app")
    app_logger.setLevel(logging.INFO)
    if not any(isinstance(handler, logging.StreamHandler) and getattr(handler, "_netpulse_handler", False)
               for handler in app_logger.handlers):
        handler = logging.StreamHandler(sys.stdout)
        handler._netpulse_handler = True
        handler.setFormatter(formatter)
        app_logger.addHandler(handler)
    app_logger.propagate = False
    _configured = True
