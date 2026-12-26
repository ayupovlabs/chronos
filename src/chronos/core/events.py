import math
from dataclasses import dataclass
from typing import Any
from uuid import UUID


def _is_json_compatible(value: Any) -> bool:
    if value is None or isinstance(value, (str, bool, int)):
        return True

    if isinstance(value, float):
        return math.isfinite(value)

    if isinstance(value, list):
        return all(_is_json_compatible(item) for item in value)

    if isinstance(value, dict):
        return all(
            isinstance(key, str) and _is_json_compatible(item)
            for key, item in value.items()
        )

    return False


def _is_json_compatible_dict(value: Any) -> bool:
    return isinstance(value, dict) and _is_json_compatible(value)


@dataclass(frozen=True, slots=True)
class NewEvent:
    process_id: UUID
    event_type: str
    payload: dict[str, Any]
    event_version: int = 1
    causation_id: UUID | None = None
    correlation_id: UUID | None = None
    actor: str = "system"

    def __post_init__(self) -> None:
        # process_id
        if not isinstance(self.process_id, UUID):
            raise TypeError("process_id must be a UUID instance")

        # event_type
        if not isinstance(self.event_type, str) or not self.event_type.strip():
            raise ValueError("event_type must be a non-empty string")

        # payload
        if not _is_json_compatible_dict(self.payload):
            raise ValueError(
                "payload must be a dict with str keys and JSON-compatible values"
            )

        # event_version (bool is a subclass of int — exclude it explicitly)
        if isinstance(self.event_version, bool) or not isinstance(
            self.event_version, int
        ):
            raise TypeError("event_version must be an int")
        if self.event_version <= 0:
            raise ValueError("event_version must be a positive integer")

        # causation_id / correlation_id
        for name in ("causation_id", "correlation_id"):
            value = getattr(self, name)
            if value is not None and not isinstance(value, UUID):
                raise TypeError(f"{name} must be a UUID or None")

        # actor
        if not isinstance(self.actor, str) or not self.actor.strip():
            raise ValueError("actor must be a non-empty string")
