import socket

from common.constants import TCP_MESSAGE_PORT
from common.framing import pack_message


class TCPClient:
    def connect_and_send(self, ip, data, port=TCP_MESSAGE_PORT):
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            client_socket.connect((ip, port))
            framed_data = pack_message(data)
            client_socket.sendall(framed_data)
            return True, None
        except Exception as e:
            return False, str(e)
        finally:
            client_socket.close()