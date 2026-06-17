"""
Quantum + Classical Channel service.

Models the physical channel between Alice and Bob in BB84.
Quantum states travel through this channel and can be intercepted.
Classical messages are public and unauthenticated (CTF vulnerability).
"""

import os
import secrets
from typing import Dict

from flask import Flask, request, jsonify

from session import ChannelSession, QubitState
from utilities import prepare_bb84_state, measure_bb84
from common import require_session

app = Flask(__name__)

sessions: Dict[str, ChannelSession] = {}


# ── Session management ──

@app.post("/session")
def create_session():
    data = request.get_json(force=True, silent=True) or {}
    sid = data.get("sid")
    n = int(data.get("n", 256))
    if not isinstance(sid, str):
        return jsonify({"error": "bad request"}), 400

    sessions[sid] = ChannelSession(sid=sid, n=n)
    return jsonify({"ok": True})


# ── Quantum channel ──

@app.post("/session/<sid>/quantum/send")
def quantum_send(sid):
    """Alice puts qubits into the quantum channel."""
    s, err = require_session(sessions, sid)
    if err:
        return err

    data = request.get_json(force=True)
    qubits = data.get("qubits", [])

    sent = 0
    for q in qubits:
        basis = q.get("basis")
        bit = str(q.get("bit"))
        if basis not in ("X", "Z") or bit not in ("0", "1"):
            continue
        qid = "Q_" + secrets.token_urlsafe(18)
        state = prepare_bb84_state(basis, bit)
        s.qubits[qid] = QubitState(basis=basis, bit=bit, state=state)
        s.qubit_order.append(qid)
        sent += 1

    return jsonify({"ok": True, "sent": sent})


@app.get("/session/<sid>/quantum/list")
def quantum_list(sid):
    """List qubit tokens currently in the channel."""
    s, err = require_session(sessions, sid)
    if err:
        return err

    qubits = [{"i": i, "qid": qid} for i, qid in enumerate(s.qubit_order)]
    return jsonify({"n": len(qubits), "qubits": qubits})


@app.post("/session/<sid>/quantum/measure")
def quantum_measure(sid):
    """Measure a qubit in transit (one-time, via QuTiP Born rule)."""
    s, err = require_session(sessions, sid)
    if err:
        return err

    data = request.get_json(force=True)
    qid = data.get("qid")
    basis = data.get("basis")

    if not isinstance(qid, str) or basis not in ("X", "Z"):
        return jsonify({"error": "bad request"}), 400

    qs = s.qubits.get(qid)
    if not qs:
        return jsonify({"error": "unknown qid"}), 404
    if qs.measured:
        return jsonify({"error": "already measured"}), 409

    result = measure_bb84(qs.state, basis)
    qs.measured = True
    return jsonify({"result": result})


@app.post("/session/<sid>/quantum/inject")
def quantum_inject(sid):
    """Inject a new qubit into the channel (e.g. Eve's intercept-resend)."""
    s, err = require_session(sessions, sid)
    if err:
        return err

    data = request.get_json(force=True)
    basis = data.get("basis")
    bit = str(data.get("bit"))
    index = data.get("index")

    if basis not in ("X", "Z") or bit not in ("0", "1"):
        return jsonify({"error": "bad request"}), 400

    qid = "Q_" + secrets.token_urlsafe(18)
    state = prepare_bb84_state(basis, bit)
    s.qubits[qid] = QubitState(basis=basis, bit=bit, state=state)

    if isinstance(index, int) and 0 <= index < len(s.qubit_order):
        s.qubit_order[index] = qid
    else:
        s.qubit_order.append(qid)

    return jsonify({"qid": qid})


# ── Classical channel (public, unauthenticated — CTF vulnerability) ──

@app.post("/session/<sid>/classic")
def classic_send(sid):
    """Post a message on the classical channel."""
    s, err = require_session(sessions, sid)
    if err:
        return err

    msg = request.get_json(force=True)
    if not isinstance(msg, dict) or "to" not in msg or "type" not in msg:
        return jsonify({"error": "bad message"}), 400

    to = msg["to"]
    if to not in s.classic:
        s.classic[to] = []
    s.classic[to].append(msg)
    return jsonify({"ok": True})


@app.get("/session/<sid>/classic/<party>")
def classic_receive(sid, party):
    """Pop next message for a party. No authentication (by design)."""
    s, err = require_session(sessions, sid)
    if err:
        return err

    queue = s.classic.get(party, [])
    if not queue:
        return jsonify({"ok": True, "msg": None})
    msg = queue.pop(0)
    return jsonify({"ok": True, "msg": msg})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5003"))
    app.run(host="0.0.0.0", port=port, debug=False)
