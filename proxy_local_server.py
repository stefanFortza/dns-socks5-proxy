import socket
from browser_socks5_client import BrowserSocks5Client
from constants import *


class ProxyLocalServer:
    def __init__(self, host=LOCAL_ADDR, port=LOCAL_PORT):
        self.host = host
        self.port = port
        self.server_socks5 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socks5.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def bind_port(self):
        self.server_socks5.bind((self.host, self.port))
        self.server_socks5.listen(5)
        print(f"Listening on {self.host}:{self.port}")

    def accept_connection(self):
        browser_socks5, _ = self.server_socks5.accept()
        browser_socks5 = BrowserSocks5Client(browser_socks5)
        print(f"Accepted connection, address:{_}")

        return browser_socks5

    def close(self):
        self.server_socks5.close()
