from typing import Dict

from flask import jsonify


def require_session(sessions: Dict, sid: str):
    """Look up a session by id. Returns (session, None) or (None, error_response)."""
    s = sessions.get(sid)
    if s is None:
        return None, (jsonify({"error": "unknown session"}), 404)
    return s, None
