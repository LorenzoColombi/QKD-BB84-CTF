"""
Bob's BB84 service.

Bob pulls qubits from the Quantum Channel, measures them in random bases,
and publishes his bases on the Classical Channel.
"""

import os
import requests as http_requests
from typing import Dict

from flask import Flask, request, jsonify

from session import BobSession
from utilities import rand_bases, b64e, xor_bytes, sha256
from common import require_session

app = Flask(__name__)

CHANNEL_URL = os.environ.get("CHANNEL_URL", "http://localhost:5003")
FLAG = os.environ.get("FLAG", "CTF{demo_flag_change_me}")

sessions: Dict[str, BobSession] = {}


@app.post("/session")
def join_session():
    data = request.get_json(force=True, silent=True) or {}
    sid = data.get("session_id")
    n = int(data.get("n", 256))
    if not isinstance(sid, str) or n < 64 or n > 8192:
        return jsonify({"error": "bad request"}), 400

    b_bases = rand_bases(n)
    s = BobSession(sid=sid, n=n, bob_bases=b_bases, bob_results=[None] * n)
    sessions[sid] = s

    # Pull qubits from the quantum channel
    r = http_requests.get(
        f"{CHANNEL_URL}/session/{sid}/quantum/list", timeout=5
    )
    qubits = r.json()["qubits"]

    # Measure each qubit through the channel
    for item in qubits:
        i = item["i"]
        qid = item["qid"]
        if i >= n:
            continue
        r = http_requests.post(
            f"{CHANNEL_URL}/session/{sid}/quantum/measure",
            json={"qid": qid, "basis": b_bases[i]},
            timeout=5,
        )
        if r.status_code == 200:
            s.bob_results[i] = int(r.json()["result"])

    # Publish Bob's bases on the classical channel (to Alice)
    http_requests.post(
        f"{CHANNEL_URL}/session/{sid}/classic",
        json={"to": "alice", "type": "bob_bases", "bases": b_bases},
        timeout=5,
    )

    measured = sum(1 for x in s.bob_results if x is not None)
    return jsonify({"ok": True, "session_id": sid, "n": n, "measured": measured})


def _derive_key_stream(key: bytes, length: int) -> bytes:
    stream = b""
    counter = 0
    while len(stream) < length:
        stream += sha256(key + counter.to_bytes(4, "big"))
        counter += 1
    return stream[:length]


@app.get("/session/<sid>/flag")
def get_flag(sid):
    s, err = require_session(sessions, sid)
    if err:
        return err

    # Read keep from classical channel if not yet received
    if s.keep is None:
        r = http_requests.get(
            f"{CHANNEL_URL}/session/{sid}/classic/bob", timeout=5
        )
        msg = r.json().get("msg")
        # Skip non-keep messages (e.g. alice_bases)
        while msg and msg.get("type") != "keep":
            r = http_requests.get(
                f"{CHANNEL_URL}/session/{sid}/classic/bob", timeout=5
            )
            msg = r.json().get("msg")
        if not msg or msg.get("type") != "keep":
            return jsonify({"error": "no keep yet"}), 400
        s.keep = msg["keep"]

    # Build sifted key from Bob's measurements at matching-basis positions
    sifted = "".join(
        str(s.bob_results[i]) if s.bob_results[i] is not None else "0"
        for i in s.keep if 0 <= i < s.n
    ).encode()

    key = sha256(sifted)
    s.key = key

    pt = FLAG.encode()
    ct = xor_bytes(pt, _derive_key_stream(key, len(pt)))

    return jsonify({
        "alg": "xor+sha256-stream",
        "ct_b64": b64e(ct),
        "info": {"n": s.n, "keep_len": len(s.keep)},
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5002"))
    app.run(host="0.0.0.0", port=port, debug=False)