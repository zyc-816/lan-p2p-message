import threading


class UnreadStore:
    def __init__(self):
        self.unread_counts = {}
        self.lock = threading.Lock()

    def increment(self, peer_node_id):
        with self.lock:
            self.unread_counts[peer_node_id] = self.unread_counts.get(peer_node_id, 0) + 1

    def clear(self, peer_node_id):
        with self.lock:
            self.unread_counts[peer_node_id] = 0

    def get_count(self, peer_node_id):
        with self.lock:
            return self.unread_counts.get(peer_node_id, 0)

    def get_all_counts(self):
        with self.lock:
            return dict(self.unread_counts)