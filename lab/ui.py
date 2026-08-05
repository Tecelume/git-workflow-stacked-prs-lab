"""Synthetic UI layer depending on the API and domain layers."""

from __future__ import annotations

from lab.api import describe_delivery
from lab.domain import DeliverySlice


def render_delivery(key: str) -> str:
    delivery = DeliverySlice(key=key, name="ui")
    payload = describe_delivery(delivery)
    return f"Delivery {payload['id']}"
