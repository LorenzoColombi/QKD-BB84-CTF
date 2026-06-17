import os


CHALLENGE_URL = os.environ.get("CHALLENGE_URL", "http://challenge:5005")


def main() -> None:
    print("=" * 66)
    print("  UNIDEAL QKD - BB84 Partial Intercept-Resend")
    print("=" * 66)
    print(f"Challenge URL: {CHALLENGE_URL}")
    print()
    print("Objective:")
    print("  Recover the plaintext flag while keeping QBER below threshold.")
    print()
    print("Workflow:")
    print("  1) POST /session/start")
    print("  2) Loop index-by-index:")
    print("     - GET  /session/<sid>/next")
    print("     - POST /session/<sid>/action   action = PASS | MEASURE Z | MEASURE X")
    print("  3) POST /session/<sid>/finalize")
    print()
    print("Hints:")
    print("  - Full intercept-resend is usually detected (QBER too high).")
    print("  - Intercepting fraction p introduces about 0.25*p extra QBER in ideal BB84.")
    print("  - Bases are revealed after transmission; use them to validate your measured bits.")
    print()
    print("Reference exploit script: /workspace/solution/solve.py")


if __name__ == "__main__":
    main()
