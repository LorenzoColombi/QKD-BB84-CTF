import os
import random
import secrets
from typing import Dict, List

from flask import Flask, jsonify, request

from common import require_session
from session import EveMeasurement, GameSession
from utilities import (
    b64e,
    bits_to_bytes,
    derive_stream,
    maybe_flip,
    measure_bb84,
    prepare_bb84_state,
    rand_bases,
    rand_bits,
    xor_bytes,
)


app = Flask(__name__)


MIN_QUBITS = 128
MAX_QUBITS = 2048
MASTER_POOL = int(os.environ.get("MASTER_POOL", "2048"))
QBER_THRESHOLD = float(os.environ.get("QBER_THRESHOLD", "0.10"))
TEST_FRACTION = float(os.environ.get("TEST_FRACTION", "0.20"))
NATURAL_NOISE = float(os.environ.get("NATURAL_NOISE", "0.015"))
MIN_KEY_BITS = int(os.environ.get("MIN_KEY_BITS", "64"))
FLAG_KEY_BITS = int(os.environ.get("FLAG_KEY_BITS", "48"))
FLAG = os.environ.get("FLAG", "flag{bb84_partial_intercept_resend}")

MASTER_BITS = rand_bits(MASTER_POOL)
MASTER_BASES = rand_bases(MASTER_POOL)

sessions: Dict[str, GameSession] = {}


def _start_session(n: int) -> GameSession:
    sid = secrets.token_urlsafe(16)
    session = GameSession(
        sid=sid,
        n=n,
        alice_bases=MASTER_BASES[:n],
        alice_bits=MASTER_BITS[:n],
        bob_bases=rand_bases(n),
        bob_results=[0] * n,
    )
    sessions[sid] = session
    return session


def _compute_qber(session: GameSession, sample_indices: List[int]) -> float:
    errors = 0
    for i in sample_indices:
        if session.bob_results[i] != int(session.alice_bits[i]):
            errors += 1
    return errors / len(sample_indices)


def _build_ciphertext(key_bits: str) -> str:
    key_bytes = bits_to_bytes(key_bits)
    stream = derive_stream(key_bytes, len(FLAG.encode()))
    ciphertext = xor_bytes(FLAG.encode(), stream)
    return b64e(ciphertext)


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.post("/session/start")
def start_session():
    data = request.get_json(force=True, silent=True) or {}
    n = int(data.get("n", 512))
    if n < MIN_QUBITS or n > min(MAX_QUBITS, MASTER_POOL):
        return jsonify({"error": "n out of range"}), 400

    session = _start_session(n)
    return jsonify(
        {
            "session_id": session.sid,
            "n": n,
            "qber_threshold": QBER_THRESHOLD,
            "test_fraction": TEST_FRACTION,
            "natural_noise": NATURAL_NOISE,
        }
    )


@app.get("/session/<sid>/next")
def next_qubit(sid):
    session, err = require_session(sessions, sid)
    if err:
        return err

    if session.next_index >= session.n:
        return jsonify({"done": True})

    return jsonify({"done": False, "index": session.next_index})


@app.post("/session/<sid>/action")
def qubit_action(sid):
    session, err = require_session(sessions, sid)
    if err:
        return err

    if session.next_index >= session.n:
        return jsonify({"error": "all qubits already processed"}), 400

    data = request.get_json(force=True, silent=True) or {}
    action = str(data.get("action", "")).strip().upper()

    i = session.next_index
    state = prepare_bb84_state(session.alice_bases[i], session.alice_bits[i])

    eve_result = None
    if action == "PASS":
        resent_state = state
    elif action in ("MEASURE Z", "MEASURE X"):
        eve_basis = action[-1]
        eve_result = measure_bb84(state, eve_basis)
        session.eve_measurements[i] = EveMeasurement(basis=eve_basis, result=eve_result)
        resent_state = prepare_bb84_state(eve_basis, str(eve_result))
    else:
        return jsonify({"error": "invalid action"}), 400

    bob_result = measure_bb84(resent_state, session.bob_bases[i])
    bob_result = maybe_flip(bob_result, NATURAL_NOISE)
    session.bob_results[i] = bob_result
    session.next_index += 1

    return jsonify({"ok": True, "index": i, "eve_result": eve_result})


@app.post("/session/<sid>/finalize")
def finalize(sid):
    session, err = require_session(sessions, sid)
    if err:
        return err

    if session.finalized:
        return jsonify(session.final_payload)

    if session.next_index < session.n:
        return jsonify({"error": "session not complete"}), 400

    sifted_indices = [
        i
        for i in range(session.n)
        if session.alice_bases[i] == session.bob_bases[i]
    ]
    if not sifted_indices:
        payload = {
            "accepted": False,
            "reason": "empty sifted key",
            "qber_est": 1.0,
            "alice_bases": session.alice_bases,
            "bob_bases": session.bob_bases,
            "sifted_indices": [],
            "sample_indices": [],
            "key_indices": [],
            "material_indices": [],
        }
        session.finalized = True
        session.final_payload = payload
        return jsonify(payload)

    sample_size = max(1, int(len(sifted_indices) * TEST_FRACTION))
    sample_indices = sorted(random.sample(sifted_indices, sample_size))
    sample_lookup = set(sample_indices)
    key_indices = [i for i in sifted_indices if i not in sample_lookup]

    qber_est = _compute_qber(session, sample_indices)

    accepted = qber_est <= QBER_THRESHOLD and len(key_indices) >= MIN_KEY_BITS
    material_indices = key_indices[:FLAG_KEY_BITS]

    if len(material_indices) < FLAG_KEY_BITS:
        accepted = False

    payload = {
        "accepted": accepted,
        "qber_est": qber_est,
        "qber_threshold": QBER_THRESHOLD,
        "n": session.n,
        "sample_size": sample_size,
        "alice_bases": session.alice_bases,
        "bob_bases": session.bob_bases,
        "sifted_indices": sifted_indices,
        "sample_indices": sample_indices,
        "key_indices": key_indices,
        "material_indices": material_indices,
        "revealed_sample": [
            {
                "index": i,
                "alice_bit": int(session.alice_bits[i]),
                "bob_bit": int(session.bob_results[i]),
            }
            for i in sample_indices
        ],
        "ciphertext_b64": None,
    }

    if accepted:
        key_bits = "".join(session.alice_bits[i] for i in material_indices)
        payload["ciphertext_b64"] = _build_ciphertext(key_bits)

    session.finalized = True
    session.final_payload = payload
    return jsonify(payload)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5005)
