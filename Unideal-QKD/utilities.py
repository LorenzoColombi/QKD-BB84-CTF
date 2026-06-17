import base64
import hashlib
import random

import qutip


_rng = random.SystemRandom()


_ket0 = qutip.basis(2, 0)
_ket1 = qutip.basis(2, 1)
_ket_plus = (_ket0 + _ket1).unit()
_ket_minus = (_ket0 - _ket1).unit()


def rand_bases(n: int) -> str:
    return "".join(_rng.choice("XZ") for _ in range(n))


def rand_bits(n: int) -> str:
    return "".join(_rng.choice("01") for _ in range(n))


def prepare_bb84_state(basis: str, bit: str) -> qutip.Qobj:
    if basis == "Z":
        return _ket0 if bit == "0" else _ket1
    return _ket_plus if bit == "0" else _ket_minus


def measure_bb84(state: qutip.Qobj, basis: str) -> int:
    projector_state = _ket0 if basis == "Z" else _ket_plus
    overlap = projector_state.dag() * state
    if isinstance(overlap, qutip.Qobj):
        value = overlap.full()[0, 0]
    else:
        value = complex(overlap)
    p0 = max(0.0, min(1.0, float(abs(value) ** 2)))
    return 0 if random.random() < p0 else 1


def maybe_flip(bit: int, probability: float) -> int:
    return 1 - bit if random.random() < probability else bit


def bits_to_bytes(bits: str) -> bytes:
    if not bits:
        return b""
    width = (len(bits) + 7) // 8
    return int(bits, 2).to_bytes(width, "big")


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def derive_stream(seed: bytes, length: int) -> bytes:
    stream = b""
    counter = 0
    while len(stream) < length:
        stream += sha256(seed + counter.to_bytes(4, "big"))
        counter += 1
    return stream[:length]


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def b64e(data: bytes) -> str:
    return base64.b64encode(data).decode()
