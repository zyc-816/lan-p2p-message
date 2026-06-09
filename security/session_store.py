import threading


class SessionStore:
    def __init__(self):
        self.sessions = {}
        self.lock = threading.Lock()

    def set_session_key(self, node_id, session_key: bytes):
        with self.lock:
            self.sessions[node_id] = session_key

    def get_session_key(self, node_id):
        with self.lock:
            return self.sessions.get(node_id)

    def has_session_key(self, node_id):
        with self.lock:
            return node_id in self.sessions