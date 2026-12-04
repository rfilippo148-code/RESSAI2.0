import pytest
from app.queues import ALL_BOT_QUEUES, BOT_QUEUE_BY_CODE
from app.tasks import _simulation_only

def test_each_bot_has_an_independent_queue():
    assert len(BOT_QUEUE_BY_CODE) == 10
    assert len(ALL_BOT_QUEUES) == 10
    assert len(set(ALL_BOT_QUEUES)) == 10

def test_simulation_task_has_no_external_side_effects():
    result = _simulation_only("CERCATORE", "test-correlation")
    assert result["status"] == "simulation_scaffold_only"
    assert result["bot_code"] == "CERCATORE"

def test_unknown_bot_is_rejected():
    with pytest.raises(ValueError):
        _simulation_only("UNKNOWN", "test-correlation")

def test_empty_correlation_id_is_rejected():
    with pytest.raises(ValueError):
        _simulation_only("CERCATORE", "")


def test_celery_declares_independent_named_queues():
    from app.celery_app import celery_app

    configured = {queue.name for queue in celery_app.conf.task_queues}
    assert configured == {"ressai.control", *ALL_BOT_QUEUES}


def test_audit_hash_is_deterministic_and_sensitive_to_payload():
    from app.audit import compute_event_hash

    first = {"action": "purchase.created", "details": {"amount": "10.00"}, "previous_hash": None}
    same_content_different_order = {
        "previous_hash": None, "details": {"amount": "10.00"}, "action": "purchase.created"
    }
    changed = {"action": "purchase.created", "details": {"amount": "11.00"}, "previous_hash": None}
    assert compute_event_hash(first) == compute_event_hash(same_content_different_order)
    assert compute_event_hash(first) != compute_event_hash(changed)


def test_bot_task_refuses_real_execution():
    from app.tasks import vendite_cycle

    with pytest.raises(ValueError):
        vendite_cycle.run("test-correlation", simulation=False)
