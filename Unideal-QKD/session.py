from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class EveMeasurement:
    basis: str
    result: int


@dataclass
class GameSession:
    sid: str
    n: int
    alice_bases: str
    alice_bits: str
    bob_bases: str
    bob_results: List[int] = field(default_factory=list)
    next_index: int = 0
    eve_measurements: Dict[int, EveMeasurement] = field(default_factory=dict)
    finalized: bool = False
    final_payload: Optional[dict] = None
