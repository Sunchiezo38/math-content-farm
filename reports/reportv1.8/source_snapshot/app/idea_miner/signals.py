from __future__ import annotations

from abc import ABC, abstractmethod


class TrendSignalProvider(ABC):
    """Future trend adapter; V1 deliberately has no undocumented trend scraper."""

    signal_name = "public_interest_signal"

    @abstractmethod
    def signal(self, subject: str) -> dict: ...
