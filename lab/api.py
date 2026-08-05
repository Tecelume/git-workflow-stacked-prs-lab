"""Synthetic API layer depending on the domain layer."""

from __future__ import annotations

from lab.domain import DeliverySlice


def describe_delivery(delivery: DeliverySlice) -> dict[str, str]:
    return {"id": delivery.identifier}
