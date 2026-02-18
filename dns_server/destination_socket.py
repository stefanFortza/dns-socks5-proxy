import socket


class DestinationSocket:
    def __init__(self, conn_id: int, dst_ip: str, dst_port: int):
        self.conn_id = conn_id
        self.dst_ip = dst_ip
        self.dst_port = dst_port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((dst_ip, dst_port))

        self.buffer = b""
        self.closed = False

    def fileno(self):
        return self.sock.fileno()

    def send(self, data: bytes):
        self.sock.sendall(data)

    def recv(self, bufsize=4096):
        return self.sock.recv(bufsize)

    def close(self):
        self.sock.close()
        self.closed = True
