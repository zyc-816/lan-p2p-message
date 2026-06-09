import threading


class ChatStore:
    def __init__(self):
        self.chats = {}
        self.lock = threading.Lock()

    def append_message(self, peer_node_id, sender_name, message_text):
        with self.lock:
            if peer_node_id not in self.chats:
                self.chats[peer_node_id] = []

            self.chats[peer_node_id].append({
                "sender_name": sender_name,
                "message_text": message_text,
            })

    def get_messages(self, peer_node_id):
        with self.lock:
            return list(self.chats.get(peer_node_id, []))