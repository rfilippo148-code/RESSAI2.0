from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import AlertmanagerWebhookPayload


def test_alertmanager_payload_parses_standard_alertmanager_fields():
    payload = AlertmanagerWebhookPayload.model_validate(
        {
            "receiver": "ressai",
            "status": "firing",
            "alerts": [
                {
                    "status": "firing",
                    "labels": {"alertname": "ApiUnavailable", "severity": "critical"},
                    "annotations": {"summary": "API non raggiungibile"},
                    "startsAt": "2026-12-04T10:00:00Z",
                    "endsAt": "0001-01-01T00:00:00Z",
                    "fingerprint": "abc123",
                }
            ],
        }
    )

    assert payload.status == "firing"
    assert len(payload.alerts) == 1
    assert payload.alerts[0].fingerprint == "abc123"
    assert payload.alerts[0].starts_at == datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
    assert payload.alerts[0].labels["severity"] == "critical"


def test_alertmanager_payload_rejects_missing_fingerprint():
    with pytest.raises(ValidationError):
        AlertmanagerWebhookPayload.model_validate(
            {
                "receiver": "ressai",
                "status": "firing",
                "alerts": [
                    {
                        "status": "firing",
                        "labels": {"alertname": "ApiUnavailable"},
                        "annotations": {},
                        "startsAt": "2026-12-04T10:00:00Z",
                    }
                ],
            }
        )


def test_alertmanager_payload_limits_batch_size():
    alert = {
        "status": "firing",
        "labels": {"alertname": "Test"},
        "annotations": {},
        "startsAt": "2026-12-04T10:00:00Z",
        "fingerprint": "fingerprint",
    }
    with pytest.raises(ValidationError):
        AlertmanagerWebhookPayload.model_validate(
            {"receiver": "ressai", "status": "firing", "alerts": [alert] * 101}
        )
