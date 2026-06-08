import socket
import threading

from common.constants import BUFFER_SIZE, SOCKET_TIMEOUT, UDP_DISCOVERY_PORT, MESSAGE_TYPE_DISCOVER
from common.protocol import decode_message


class DiscoveryListener:
    def __init__(self, current_node_id, on_node_discovered, stop_event=None):
        self.current_node_id = current_node_id
        self.on_node_discovered = on_node_discovered
        self.stop_event = stop_event or threading.Event()
        self.thread = None

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()

    def _listen_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        while not self.stop_event.is_set():
            try:
                data, address = sock.recvfrom(BUFFER_SIZE)
            except socket.timeout:
                continue

            try:
                message = decode_message(data)
            except Exception:
                continue

            if message.get("type") != MESSAGE_TYPE_DISCOVER:
                continue

            sender_id = message.get("sender_id")
            if sender_id == self.current_node_id:
                continue

            payload = message.get("payload", {})
            node_info = {
                "node_id": sender_id,
                "username": message.get("sender_name", "未知用户"),
                "ip": address[0],
                "tcp_port": payload.get("tcp_port"),
            }

            self.on_node_discovered(node_info)

        sock.close()