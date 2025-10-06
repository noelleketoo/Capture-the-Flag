from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from ctf_core import Position


@dataclass(frozen=True)
class Node:
    position: Position
    parent: Optional[Node] = None
    cost: float = 0.0
