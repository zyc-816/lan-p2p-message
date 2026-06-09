import threading


class HandshakeStore:
    def __init__(self):
        self.completed_peers = set()
        self.lock = threading.Lock()

    def mark_completed(self, node_id):
        with self.lock:
            self.completed_peers.add(node_id)

    def is_completed(self, node_id):
        with self.lock:
            return node_id in self.completed_peers

    def remove(self, node_id):
        with self.lock:
            self.completed_peers.discard(node_id)