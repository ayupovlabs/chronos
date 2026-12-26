from dataclasses import FrozenInstanceError
from uuid import uuid4

import pytest

from chronos.core.events import NewEvent


def test_new_event_created_with_required_fields_and_defaults() -> None:
    process_id = uuid4()
    payload = {"foo": "bar"}

    event = NewEvent(process_id=process_id, event_type="created", payload=payload)

    assert event.process_id == process_id
    assert event.event_type == "created"
    assert event.payload == payload

    assert event.event_version == 1
    assert event.causation_id is None
    assert event.correlation_id is None
    assert event.actor == "system"


def test_event_type_cannot_be_reassigned() -> None:
    event = NewEvent(
        process_id=uuid4(),
        event_type="created",
        payload={},
    )

    with pytest.raises(FrozenInstanceError):
        event.event_type = "updated"


# ---------- helpers ----------


def make_event(**overrides) -> NewEvent:
    base = dict(
        process_id=uuid4(),
        event_type="created",
        payload={"foo": "bar"},
    )
    base.update(overrides)
    return NewEvent(**base)


# ---------- event_type ----------


@pytest.mark.parametrize("bad_event_type", ["", "   ", "\t\n"])
def test_empty_event_type_rejected(bad_event_type):
    with pytest.raises(ValueError):
        make_event(event_type=bad_event_type)


# ---------- event_version ----------


@pytest.mark.parametrize("bad_version", [0, -1, -100])
def test_non_positive_event_version_rejected(bad_version):
    with pytest.raises(ValueError):
        make_event(event_version=bad_version)


def test_bool_event_version_rejected():
    # bool is a subclass of int, но не должен приниматься как event_version
    with pytest.raises(TypeError):
        make_event(event_version=True)


# ---------- payload ----------


def test_payload_with_non_json_serializable_value_rejected():
    with pytest.raises(ValueError):
        make_event(payload={"bad": object()})


def test_payload_with_nan_rejected():
    with pytest.raises(ValueError):
        make_event(payload={"bad": float("nan")})


@pytest.mark.parametrize("bad_payload", [None, "string", [1, 2], 42, (("a", 1),)])
def test_non_dict_payload_rejected(bad_payload):
    with pytest.raises(ValueError):
        make_event(payload=bad_payload)


def test_nested_dict_with_non_string_key_rejected() -> None:
    with pytest.raises(ValueError):
        make_event(payload={"metadata": {123: "value"}})


def test_payload_with_infinity_rejected() -> None:
    with pytest.raises(ValueError):
        make_event(payload={"value": float("inf")})


def test_payload_with_valid_nested_values_accepted() -> None:
    payload = {
        "name": "payment",
        "amount": 1500,
        "active": True,
        "metadata": {
            "tags": ["api", "worker"],
            "optional": None,
        },
    }

    event = make_event(payload=payload)

    assert event.payload == payload
