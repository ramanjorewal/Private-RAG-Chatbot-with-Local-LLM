import os
import uuid

SESSION_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "session_id.txt")
DEFAULT_USERNAME = os.environ.get("DEFAULT_USERNAME", "anonymous")

def _load_or_create_session_id():
    # Persist a single session_id so all messages for this desktop app instance
    # share the same partition key in DynamoDB
    try:
        if os.path.exists(SESSION_FILE):
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                sid = f.read().strip()
                if sid:
                    return sid
        sid = f"session_{uuid.uuid4()}"
        with open(SESSION_FILE, "w", encoding="utf-8") as f:
            f.write(sid)
        return sid
    except Exception:
        # If disk I/O fails, fall back to a non-persistent session id
        return f"session_{uuid.uuid4()}"

def get_current_user():
    session_id = _load_or_create_session_id()
    return {
        "username": DEFAULT_USERNAME,
        "email": "",
        "session_id": session_id
    }
