from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any

@dataclass(frozen=True)
class TTSResult:
    path: Path
    duration: float
    metadata: dict[str, Any]

class TTSProvider(ABC):
    @abstractmethod
    def synthesize(self, text: str, output: Path, *, seed: int) -> TTSResult: ...
