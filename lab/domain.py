"""Synthetic domain layer."""

from __future__ import annotations

import re
from dataclasses import dataclass


LAB_KEY = re.compile(r"^LAB-[0-9]+$")


@dataclass(frozen=True)
class DeliverySlice:
    key: str
    name: str

    def __post_init__(self) -> None:
        if not LAB_KEY.fullmatch(self.key):
            raise ValueError("invalid delivery key")

    @property
    def identifier(self) -> str:
        return f"{self.key}:{self.name}"
