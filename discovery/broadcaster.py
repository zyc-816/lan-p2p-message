import socket
import threading
import time

from common.constants import (
    DISCOVERY_INTERVAL,
    MESSAGE_TYPE_DISCOVER,
    TCP_MESSAGE_PORT,
    UDP_DISCOVERY_PORT,
)
from common.protocol import build_message, encode_message


class DiscoveryBroadcaster:
    def __init__(self, node_id, username, stop_event=None):
        self.node_id = node_id
        self.username = username
        self.stop_event = stop_event or threading.Event()
        self.thread = None
        self.sock = None

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.thread = threading.Thread(target=self._broadcast_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass

    def _broadcast_loop(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        except Exception as e:
            print(f"UDP广播启动失败: {e}")
            return

        while not self.stop_event.is_set():
            try:
                message = build_message(
                    message_type=MESSAGE_TYPE_DISCOVER,
                    sender_id=self.node_id,
                    sender_name=self.username,
                    payload={"tcp_port": TCP_MESSAGE_PORT},
                )
                data = encode_message(message)
                self.sock.sendto(data, ("255.255.255.255", UDP_DISCOVERY_PORT))
                print(f"已广播在线消息：{self.username}")
            except OSError as e:
                if self.stop_event.is_set():
                    break
                print(f"UDP广播异常: {e}")

            time.sleep(DISCOVERY_INTERVAL)