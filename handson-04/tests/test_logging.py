import io
import json
import logging

import structlog

from app.logging_config import configure_logging, redact_sensitive_fields


def test_structured_log_fields_and_request_id(registered_client):
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            redact_sensitive_fields,
        ],
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.JSONRenderer(),
        ],
    ))
    app_logger = logging.getLogger("app")
    app_logger.addHandler(handler)

    response = registered_client.get("/health", headers={"X-Request-ID": "trace-log-test"})
    structlog.contextvars.clear_contextvars()

    app_logger.removeHandler(handler)
    lines = [line for line in stream.getvalue().splitlines() if line]
    assert lines
    event = json.loads(lines[-1])
    assert event["event"] == "request_completed"
    assert event["level"] in ("info", "debug")
    assert "timestamp" in event
    assert event["request_id"] == "trace-log-test"
    assert "status_code" in event
    assert "duration_ms" in event


def test_sensitive_redaction_and_safe_device_id():
    event = {
        "event": "device_registered",
        "device_id": "RTR-TEST",
        "TOKEN": "DEMO-DO-NOT-USE",
        "api_key": "DEMO-DO-NOT-USE",
    }
    cleaned = redact_sensitive_fields(None, None, event.copy())
    rendered = json.loads(structlog.processors.JSONRenderer()(None, None, cleaned))

    assert rendered["TOKEN"] == "***"
    assert rendered["api_key"] == "***"
    assert rendered["device_id"] == "RTR-TEST"
