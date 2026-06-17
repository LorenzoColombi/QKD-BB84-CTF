from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class QubitState:
    basis: str   # 'X' or 'Z'
    bit: str     # '0' or '1'
    state: object = None   # qutip.Qobj ket
    measured: bool = False


# ── Channel (quantum + classical transit) ──

@dataclass
class ChannelSession:
    sid: str
    n: int
    qubits: Dict[str, QubitState] = field(default_factory=dict)
    qubit_order: List[str] = field(default_factory=list)
    classic: Dict[str, List[dict]] = field(
        default_factory=lambda: {"alice": [], "bob": []}
    )


# ── Alice (local secrets only) ──

@dataclass
class AliceSession:
    sid: str
    n: int
    alice_bases: str = ""
    alice_bits: str = ""


# ── Bob (local measurements + key derivation) ──

@dataclass
class BobSession:
    sid: str
    n: int
    bob_bases: str = ""
    bob_results: List[Optional[int]] = field(default_factory=list)
    keep: Optional[List[int]] = None
    key: Optional[bytes] = None
