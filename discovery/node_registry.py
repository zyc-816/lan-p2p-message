import threading
import time


class NodeRegistry:
    def __init__(self, expire_seconds=15):
        self.nodes = {}
        self.lock = threading.Lock()
        self.expire_seconds = expire_seconds

    def update_node(self, node_info):
        node_id = node_info["node_id"]
        with self.lock:
            self.nodes[node_id] = {
                **node_info,
                "last_seen": time.time(),
            }

    def remove_expired_nodes(self):
        now = time.time()
        with self.lock:
            expired_ids = [
                node_id
                for node_id, node in self.nodes.items()
                if now - node["last_seen"] > self.expire_seconds
            ]
            for node_id in expired_ids:
                del self.nodes[node_id]

    def get_nodes(self):
        self.remove_expired_nodes()
        with self.lock:
            return list(self.nodes.values())

    def get_online_node_map(self):
        self.remove_expired_nodes()
        with self.lock:
            return {node_id: dict(node_info) for node_id, node_info in self.nodes.items()}