import hashlib
import base64
import random

import numpy as np
import qutip


# ----------------------------
# Utilities
# ----------------------------
def rand_bases(n: int) -> str:
    return "".join(random.choice("XZ") for _ in range(n))

def rand_bits(n: int) -> str:
    return "".join(random.choice("01") for _ in range(n))

def b64e(b: bytes) -> str:
    return base64.b64encode(b).decode()

def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))

def sha256(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


# ----------------------------
# QuTiP BB84 helpers
# ----------------------------
_ket0 = qutip.basis(2, 0)
_ket1 = qutip.basis(2, 1)
_ket_plus  = (_ket0 + _ket1).unit()   # |+>
_ket_minus = (_ket0 - _ket1).unit()   # |->

def prepare_bb84_state(basis: str, bit: str) -> qutip.Qobj:
    """Prepare a BB84 qubit state as a QuTiP ket."""
    if basis == "Z":
        return _ket0 if bit == "0" else _ket1
    else:  # X basis
        return _ket_plus if bit == "0" else _ket_minus

def measure_bb84(state: qutip.Qobj, basis: str) -> int:
    """Measure a BB84 qubit in the given basis using Born rule."""
    if basis == "Z":
        proj0 = _ket0
    else:  # X basis
        proj0 = _ket_plus

    overlap = proj0.dag() * state
    # overlap may be a Qobj (1x1) or a scalar depending on QuTiP version
    if isinstance(overlap, qutip.Qobj):
        val = overlap.full()[0, 0]
    else:
        val = complex(overlap)
    p0 = float(abs(val) ** 2)
    return 0 if np.random.random() < p0 else 1
