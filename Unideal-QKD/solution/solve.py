import base64
import hashlib
import os
import random
from typing import Dict, Tuple

import requests


CHALLENGE_URL = os.environ.get("CHALLENGE_URL", "http://localhost:5005")
N = int(os.environ.get("N", "512"))
INTERCEPT_P = float(os.environ.get("INTERCEPT_P", "0.32"))
MAX_ATTEMPTS = int(os.environ.get("MAX_ATTEMPTS", "80"))


def bits_to_bytes(bits: str) -> bytes:
    width = (len(bits) + 7) // 8
    return int(bits, 2).to_bytes(width, "big")


def derive_stream(seed: bytes, length: int) -> bytes:
    out = b""
    counter = 0
    while len(out) < length:
        out += hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
        counter += 1
    return out[:length]


def decrypt_flag(ciphertext_b64: str, key_bits: str) -> str:
    key_bytes = bits_to_bytes(key_bits)
    ciphertext = base64.b64decode(ciphertext_b64)
    stream = derive_stream(key_bytes, len(ciphertext))
    plain = bytes(c ^ k for c, k in zip(ciphertext, stream))
    return plain.decode(errors="ignore")


def run_session(known_bits: Dict[int, str]) -> Tuple[bool, str]:
    start = requests.post(f"{CHALLENGE_URL}/session/start", json={"n": N}, timeout=10)
    start.raise_for_status()
    sid = start.json()["session_id"]

    local_measures = {}

    while True:
        nxt = requests.get(f"{CHALLENGE_URL}/session/{sid}/next", timeout=10)
        nxt.raise_for_status()
        payload = nxt.json()
        if payload["done"]:
            break

        i = payload["index"]
        if random.random() < INTERCEPT_P:
            basis = random.choice(["Z", "X"])
            action = f"MEASURE {basis}"
            result = requests.post(
                f"{CHALLENGE_URL}/session/{sid}/action",
                json={"action": action},
                timeout=10,
            )
            result.raise_for_status()
            local_measures[i] = (basis, str(result.json()["eve_result"]))
        else:
            result = requests.post(
                f"{CHALLENGE_URL}/session/{sid}/action",
                json={"action": "PASS"},
                timeout=10,
            )
            result.raise_for_status()

    final = requests.post(f"{CHALLENGE_URL}/session/{sid}/finalize", timeout=10)
    final.raise_for_status()
    data = final.json()

    alice_bases = data["alice_bases"]
    for i, (basis, bit) in local_measures.items():
        if alice_bases[i] == basis:
            known_bits[i] = bit

    accepted = bool(data["accepted"])
    qber_est = float(data["qber_est"])
    material = data["material_indices"]
    known_count = sum(1 for i in material if i in known_bits)

    print(
        f"[session {sid[:8]}] accepted={accepted} qber={qber_est:.4f} "
        f"material_known={known_count}/{len(material)} total_known={len(known_bits)}"
    )

    if not accepted:
        return False, ""

    if any(i not in known_bits for i in material):
        return False, ""

    key_bits = "".join(known_bits[i] for i in material)
    plaintext = decrypt_flag(data["ciphertext_b64"], key_bits)
    return True, plaintext


def main():
    known_bits: Dict[int, str] = {}

    for attempt in range(1, MAX_ATTEMPTS + 1):
        ok, plaintext = run_session(known_bits)
        if ok and plaintext.startswith("flag{"):
            print(f"[+] solved in {attempt} attempts")
            print(f"[+] {plaintext}")
            return

    print("[-] failed to recover flag in budget, try increasing MAX_ATTEMPTS or tuning INTERCEPT_P")


if __name__ == "__main__":
    main()
