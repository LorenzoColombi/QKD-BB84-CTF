from flask import jsonify


def require_session(sessions, sid: str):
    session = sessions.get(sid)
    if session is None:
        return None, (jsonify({"error": "unknown session"}), 404)
    return session, None
