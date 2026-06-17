#!/usr/bin/env python3
"""CTF Challenge briefing - shown when Eve's shell starts."""

CYAN    = "\033[96m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
RED     = "\033[91m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
RESET   = "\033[0m"

BANNER = rf"""
{RED}
   ██████  ██    ██  █████  ███    ██ ████████ ██    ██ ███    ███
  ██    ██ ██    ██ ██   ██ ████   ██    ██    ██    ██ ████  ████
  ██    ██ ██    ██ ███████ ██ ██  ██    ██    ██    ██ ██ ████ ██
  ██ ▄▄ ██ ██    ██ ██   ██ ██  ██ ██    ██    ██    ██ ██  ██  ██
   ██████   ██████  ██   ██ ██   ████    ██     ██████  ██      ██
      ▀▀
  ██   ██ ███████ ██ ███████ ████████
  ██   ██ ██      ██ ██         ██
  ███████ █████   ██ ███████    ██
  ██   ██ ██      ██      ██   ██
  ██   ██ ███████ ██ ███████   ██
{RESET}
{DIM}  ─────────────────────────────────────────────────────{RESET}
{BOLD}  BB84 Quantum Key Distribution - MITM Challenge{RESET}
{DIM}  ─────────────────────────────────────────────────────{RESET}
"""

BRIEFING = f"""
{YELLOW}═══  SCENARIO  ═══{RESET}

  Alice and Bob are exchanging a secret key using the {CYAN}BB84 protocol{RESET}.
  Alice sends qubits through a {CYAN}Quantum Channel{RESET} and they reconcile
  their bases over a {CYAN}Classical Channel{RESET}.

  Bob encrypts a {GREEN}FLAG{RESET} with the derived key and serves it at his
  {DIM}/flag{RESET} endpoint. Your job: {RED}steal the flag{RESET}.

{YELLOW}═══  ARCHITECTURE  ═══{RESET}

  {GREEN}Alice{RESET} ──── qubit ────►  {CYAN}Quantum Channel{RESET}  ────►  {GREEN}Bob{RESET}
  {GREEN}Alice{RESET} ◄── classical ──► {CYAN}Classical Channel{RESET} ◄──►  {GREEN}Bob{RESET}
                            {RED}▲
                         You are here{RESET}

{YELLOW}═══  SERVICES  ═══{RESET}

  {GREEN}Alice{RESET}    →  $ALICE_URL
  {GREEN}Bob{RESET}      →  $BOB_URL
  {CYAN}Channel{RESET}  →  $CHANNEL_URL

{YELLOW}═══  CHANNEL API  ═══{RESET}

  {BOLD}Quantum endpoints:{RESET}
    GET  /session/<sid>/quantum/list      → list qubit tokens in transit
    POST /session/<sid>/quantum/measure   → measure a qubit (Born rule, one-shot)
                                            body: {{"qid": "...", "basis": "X"|"Z"}}
    POST /session/<sid>/quantum/inject    → inject a new qubit at an index
                                            body: {{"basis": "X"|"Z", "bit": 0|1, "index": <i>}}

  {BOLD}Classical endpoints:{RESET}
    POST /session/<sid>/classic           → post a message  body: {{"to": "alice"|"bob", ...}}
    GET  /session/<sid>/classic/<party>   → pop next message for alice or bob

  {BOLD}Other endpoints:{RESET}
    POST $ALICE_URL/session               → Alice starts a new key exchange
                                            body: {{"n": 256}}  → returns {{"session_id": "..."}}
    POST $ALICE_URL/session/<sid>/reconcile → Alice computes the keep list
    POST $BOB_URL/session                 → Bob joins a session and measures qubits
                                            body: {{"session_id": "...", "n": 256}}
    GET  $BOB_URL/session/<sid>/flag      → Bob returns the encrypted flag

{YELLOW}═══  HINTS  ═══{RESET}

  {DIM}1. The classical channel has {RED}no authentication{DIM}. Anyone can read and write.{RESET}
  {DIM}2. Qubits in the quantum channel can be measured only once.{RESET}
  {DIM}3. Think about the order of operations: who sends, who receives, who goes first?{RESET}
  {DIM}4. You have {CYAN}requests{DIM}, {CYAN}numpy{DIM}, and {CYAN}hashlib{DIM} available. Write your exploit in Python.{RESET}

{YELLOW}═══  OBJECTIVE  ═══{RESET}

  Recover the plaintext flag from Bob's encrypted response.
  The encryption is {CYAN}XOR + SHA256-stream cipher{RESET}.
  If you have the right key, you win.

  {GREEN}Good luck, Eve.{RESET}
"""

import os

if __name__ == "__main__":
    # Expand env vars in output
    text = BANNER + BRIEFING
    for var in ("ALICE_URL", "BOB_URL", "CHANNEL_URL"):
        text = text.replace(f"${var}", os.environ.get(var, f"<{var}>"))
    print(text)
