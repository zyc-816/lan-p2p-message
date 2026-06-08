import threading
import time


class NodeRegistry:
    def __init__(self):
        self.nodes = {}
        self.lock = threading.Lock()

    def update_node(self, node_info):
        node_id = node_info["node_id"]
        with self.lock:
            self.nodes[node_id] = {
                **node_info,
                "last_seen": time.time(),
            }

    def get_nodes(self):
        with self.lock:
            return list(self.nodes.values())