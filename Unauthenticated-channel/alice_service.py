"""
Alice's BB84 service.

Alice generates random bases/bits, sends qubits through the Quantum Channel,
and publishes her bases on the Classical Channel.
"""

import os
import secrets
import requests as http_requests
from typing import Dict

from flask import Flask, request, jsonify

from session import AliceSession
from utilities import rand_bases, rand_bits
from common import require_session

app = Flask(__name__)

CHANNEL_URL = os.environ.get("CHANNEL_URL", "http://localhost:5003")

sessions: Dict[str, AliceSession] = {}


@app.post("/session")
def create_session():
    data = request.get_json(force=True, silent=True) or {}
    n = int(data.get("n", 256))
    if n < 64 or n > 8192:
        return jsonify({"error": "n out of range"}), 400

    sid = secrets.token_urlsafe(16)
    a_bases = rand_bases(n)
    a_bits = rand_bits(n)

    s = AliceSession(sid=sid, n=n, alice_bases=a_bases, alice_bits=a_bits)
    sessions[sid] = s

    # Register session on the channel
    http_requests.post(
        f"{CHANNEL_URL}/session", json={"sid": sid, "n": n}, timeout=5
    )

    # Send qubits into the quantum channel
    qubits = [{"basis": a_bases[i], "bit": a_bits[i]} for i in range(n)]
    http_requests.post(
        f"{CHANNEL_URL}/session/{sid}/quantum/send",
        json={"qubits": qubits}, timeout=10,
    )

    # Publish Alice's bases on the classical channel (to Bob)
    http_requests.post(
        f"{CHANNEL_URL}/session/{sid}/classic",
        json={"to": "bob", "type": "alice_bases", "bases": a_bases},
        timeout=5,
    )

    return jsonify({"session_id": sid, "n": n})


@app.post("/session/<sid>/reconcile")
def reconcile(sid):
    """Read Bob's bases from the classical channel, compute keep, publish it."""
    s, err = require_session(sessions, sid)
    if err:
        return err

    # Read bob_bases from Alice's classical mailbox
    r = http_requests.get(
        f"{CHANNEL_URL}/session/{sid}/classic/alice", timeout=5
    )
    msg = r.json().get("msg")
    if not msg or msg.get("type") != "bob_bases":
        return jsonify({"error": "bob_bases not available yet"}), 400

    bob_bases = msg["bases"]
    keep = [i for i in range(s.n) if bob_bases[i] == s.alice_bases[i]]

    # Publish keep on the classical channel (to Bob)
    http_requests.post(
        f"{CHANNEL_URL}/session/{sid}/classic",
        json={"to": "bob", "type": "keep", "keep": keep},
        timeout=5,
    )

    return jsonify({"ok": True, "keep_len": len(keep)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=False)