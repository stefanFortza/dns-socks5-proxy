import socket
from constants import *
from struct import pack, unpack
from dns_client.dns_client import DNSClient
from logger import logger
import select
import time


class BrowserSocks5Client:
    def __init__(self, sock: socket.socket):
        self.sock = sock
        # self.sock.setblocking(1)
        # Create DNS Client
        self.dns_client = DNSClient()

    def run(self):
        print("Running browser socks5 client")
        self.negotiate()
        address_and_port = self.get_request_address_and_port()

        if address_and_port is None:
            print("Invalid request")
            self.send(VER + M_NOTAVAILABLE)
            return

        self.send_success_reply()

        address, port = address_and_port
        print(type(address), type(port))
        # Tell dns server that he must create a new tcp connection with the address and port
        conn_id = self.dns_client.send_connection_request(address, port)
        logger.info(f"Connection ID received: {conn_id}")

        self.sock.setblocking(False)

        while True:
            # Use select to check if browser sent data
            rlist, _, _ = select.select([self.sock], [], [], 0)

            # 1. If browser sent data, send it to DNS server
            if rlist:
                try:
                    browser_data = self.recv()
                    if not browser_data:
                        print("Browser closed connection")
                        break
                    # Send data to DNS server with SEND opcode
                    self.dns_client.send_data(browser_data)
                except Exception as e:
                    print(f"Error reading from browser: {e}")
                    break

            # 2. Poll DNS server for data to send to browser
            dns_data = self.dns_client.poll()
            if dns_data:
                try:
                    self.send(dns_data)
                except socket.error as e:
                    print(f"Error sending data to browser: {e}")
                    break

        # Optional: sleep to avoid busy loop
        # time.sleep(0.05)

        # print(self.recv())

        pass

    def send_success_reply(self):
        # +----+-----+-------+------+----------+----------+
        # |VER | REP |  RSV  | ATYP | BND.ADDR | BND.PORT |
        # +----+-----+-------+------+----------+----------+
        reply = VER + b"\00" + b"\x00" + ATYP_IPV4
        reply += socket.inet_aton("0.0.0.0") + pack(">H", 1080)
        self.send(reply)

    def get_request_address_and_port(self):

        # +----+-----+-------+------+----------+----------+
        # |VER | CMD |  RSV  | ATYP | DST.ADDR | DST.PORT |
        # +----+-----+-------+------+----------+----------+
        socks5_request = self.recv()
        logger.info(f"Received SOCKS5 request: {socks5_request}")

        # Check VER, CMD and RSV
        if (
            socks5_request[0:1] != VER
            or socks5_request[1:2] != CMD_CONNECT
            or socks5_request[2:3] != b"\x00"
        ):
            return None

        # IPV4
        if socks5_request[3:4] == ATYP_IPV4:
            dst_addr: str = socket.inet_ntoa(socks5_request[4:-2])
            dst_port: int = unpack(">H", socks5_request[8 : len(socks5_request)])[0]

        # DOMAIN NAME
        elif socks5_request[3:4] == ATYP_DOMAINNAME:
            sz_domain_name = socks5_request[4]
            dst_addr = socks5_request[5 : 5 + sz_domain_name].decode()
            port_to_unpack = socks5_request[5 + sz_domain_name : len(socks5_request)]
            dst_port = unpack(">H", port_to_unpack)[0]
        else:
            return None

        logger.info(f"Destination address: {dst_addr}, port: {dst_port}")
        return (dst_addr, dst_port)

    def negotiate(self):
        print("Subnegotiating")
        identification_package = self.recv()
        method = self.get_method_from_identification_package(identification_package)

        # Server Method selection message
        # +----+--------+
        # |VER | METHOD |
        # +----+--------+
        if method != M_NOAUTH:
            return False
        reply = VER + method
        self.send(reply)
        return True

    def get_method_from_identification_package(self, identification_packet: bytes):
        # Client Version identifier/method selection message
        # +----+----------+----------+
        # |VER | NMETHODS | METHODS  |
        # +----+----------+----------+
        print(identification_packet)

        # VER field
        if VER != identification_packet[0:1]:
            return M_NOTAVAILABLE

        # METHODS fields
        nmethods = identification_packet[1]
        methods = identification_packet[2:]

        if len(methods) != nmethods:
            return M_NOTAVAILABLE
        for method in methods:
            if method == ord(M_NOAUTH):
                return M_NOAUTH
        return M_NOTAVAILABLE

    def recv(self, bufsize=4096):
        return self.sock.recv(bufsize)

    def send(self, data: bytes):
        return self.sock.send(data)

    def close(self):
        self.sock.close()
