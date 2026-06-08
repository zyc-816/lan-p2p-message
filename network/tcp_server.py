import socket
import threading

from common.constants import BUFFER_SIZE, SOCKET_TIMEOUT, TCP_MESSAGE_PORT
from common.framing import unpack_from_buffer


class TCPServer:
    def __init__(self, on_client_connected=None, on_message_received=None, stop_event=None):
        self.on_client_connected = on_client_connected
        self.on_message_received = on_message_received
        self.stop_event = stop_event or threading.Event()
        self.thread = None
        self.server_socket = None

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception:
                pass

    def _listen_loop(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(("", TCP_MESSAGE_PORT))
            self.server_socket.listen(5)
            self.server_socket.settimeout(SOCKET_TIMEOUT)
            print(f"TCP服务端已启动，监听端口 {TCP_MESSAGE_PORT}")
        except Exception as e:
            print(f"TCP服务端启动失败: {e}")
            return

        while not self.stop_event.is_set():
            try:
                client_socket, client_address = self.server_socket.accept()
            except socket.timeout:
                continue
            except OSError as e:
                if self.stop_event.is_set():
                    break
                print(f"TCP accept异常: {e}")
                continue

            if self.on_client_connected:
                self.on_client_connected(client_address)

            client_thread = threading.Thread(
                target=self._handle_client,
                args=(client_socket, client_address),
                daemon=True
            )
            client_thread.start()

    def _handle_client(self, client_socket, client_address):
        buffer = b""

        with client_socket:
            while not self.stop_event.is_set():
                try:
                    data = client_socket.recv(BUFFER_SIZE)
                    if not data:
                        break
                except OSError:
                    break

                buffer += data
                messages, buffer = unpack_from_buffer(buffer)

                for message_data in messages:
                    if self.on_message_received:
                        self.on_message_received(client_address, message_data)