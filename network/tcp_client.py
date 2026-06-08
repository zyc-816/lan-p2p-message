import socket

from common.constants import TCP_MESSAGE_PORT


class TCPClient:
    def connect_and_send(self, ip, data, port=TCP_MESSAGE_PORT):
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            client_socket.connect((ip, port))
            client_socket.sendall(data)
            return True, None
        except Exception as e:
            return False, str(e)
        finally:
            client_socket.close()