"""
Eve's MITM attack on the BB84 QKD protocol.

Architecture:
  Alice ──► [Quantum Channel] ──► Bob
                 ↑ Eve intercepts here
  Alice ◄──► [Classical Channel] ◄──► Bob
                 ↑ Eve reads/forges here

Strategy:
  1. Alice sends qubits through the quantum channel.
  2. Eve intercepts qubits from the channel and measures them.
  3. Eve re-injects new qubits (prepared from her results).
  4. Bob pulls from the channel and gets Eve's qubits.
  5. Eve reads both parties' bases from the classical channel.
  6. Eve forges the 'keep' list (only triple-matching positions → 0% errors).
  7. Eve derives the same key as Bob and decrypts the flag.
"""

import os
import base64
import requests

from utilities import rand_bases, sha256, xor_bytes

ALICE_URL = os.environ.get("ALICE_URL", "http://localhost:5001")
BOB_URL = os.environ.get("BOB_URL", "http://localhost:5002")
CHANNEL_URL = os.environ.get("CHANNEL_URL", "http://localhost:5003")


def attack(n: int = 256) -> str:
    # ── Phase 1: Alice creates session (qubits go into the channel) ──
    r = requests.post(f"{ALICE_URL}/session", json={"n": n})
    r.raise_for_status()
    sid = r.json()["session_id"]
    n = r.json()["n"]
    print(f"[Eve] Session created: {sid}  (n={n})")

    # ── Phase 2: Intercept qubits from the quantum channel ──
    r = requests.get(f"{CHANNEL_URL}/session/{sid}/quantum/list")
    r.raise_for_status()
    qubits = r.json()["qubits"]

    eve_bases = rand_bases(n)
    eve_results = [0] * n

    for item in qubits:
        i = item["i"]
        qid = item["qid"]
        r = requests.post(
            f"{CHANNEL_URL}/session/{sid}/quantum/measure",
            json={"qid": qid, "basis": eve_bases[i]},
        )
        r.raise_for_status()
        eve_results[i] = r.json()["result"]

    print(f"[Eve] Intercepted and measured {n} qubits from quantum channel")

    # ── Phase 3: Re-inject new qubits into the channel ──
    for i in range(n):
        r = requests.post(
            f"{CHANNEL_URL}/session/{sid}/quantum/inject",
            json={"basis": eve_bases[i], "bit": eve_results[i], "index": i},
        )
        r.raise_for_status()

    print(f"[Eve] Re-injected {n} qubits into quantum channel")

    # ── Phase 4: Let Bob join (he pulls Eve's qubits from channel) ──
    r = requests.post(
        f"{BOB_URL}/session",
        json={"session_id": sid, "n": n},
    )
    r.raise_for_status()
    print(f"[Eve] Bob joined and measured {r.json()['measured']} qubits")

    # ── Phase 5: Intercept bases from the classical channel ──
    # Alice's bases (addressed to Bob) — steal from Bob's mailbox
    r = requests.get(f"{CHANNEL_URL}/session/{sid}/classic/bob")
    alice_msg = r.json()["msg"]
    assert alice_msg["type"] == "alice_bases"
    alice_bases = alice_msg["bases"]

    # Bob's bases (addressed to Alice) — steal from Alice's mailbox
    r = requests.get(f"{CHANNEL_URL}/session/{sid}/classic/alice")
    bob_msg = r.json()["msg"]
    assert bob_msg["type"] == "bob_bases"
    bob_bases = bob_msg["bases"]

    print(f"[Eve] Intercepted bases from classical channel")

    # ── Phase 6: Forge the keep list ──
    # Only positions where ALL THREE bases match → zero errors
    forged_keep = [
        i for i in range(n)
        if alice_bases[i] == eve_bases[i] == bob_bases[i]
    ]
    print(f"[Eve] Forged keep: {len(forged_keep)} / {n} positions "
          f"({100 * len(forged_keep) / n:.1f}%)")

    # ── Phase 7: Send forged keep to Bob via classical channel ──
    r = requests.post(
        f"{CHANNEL_URL}/session/{sid}/classic",
        json={"to": "bob", "type": "keep", "keep": forged_keep},
    )
    r.raise_for_status()

    # ── Phase 8: Derive the same sifted key as Bob ──
    sifted = "".join(str(eve_results[i]) for i in forged_keep).encode()
    key = sha256(sifted)

    # ── Phase 9: Get the encrypted flag from Bob ──
    r = requests.get(f"{BOB_URL}/session/{sid}/flag")
    r.raise_for_status()
    data = r.json()
    ct = base64.b64decode(data["ct_b64"])

    # ── Phase 10: Decrypt ──
    stream = b""
    counter = 0
    while len(stream) < len(ct):
        stream += sha256(key + counter.to_bytes(4, "big"))
        counter += 1
    flag = xor_bytes(ct, stream[: len(ct)])

    return flag.decode()


if __name__ == "__main__":
    flag = attack()
    print(f"\n[Eve] FLAG = {flag}")
