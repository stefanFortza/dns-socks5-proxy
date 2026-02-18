from scapy.layers.inet import IP, UDP
from scapy.layers.dns import DNS, DNSQR, DNSRR
from dns_response import DNSResponse
import socket
import os
from logger import logger
from dns_request import DNSRequest
import select


class DNSTunnelServer:
    def __init__(self, address: tuple[str, int]):
        self.address = address
        self.dns_server = socket.socket(
            socket.AF_INET, socket.SOCK_DGRAM, proto=socket.IPPROTO_UDP
        )

    def bind(self):
        self.dns_server.bind(self.address)
        logger.info(f"Server bound to {self.address[0]}:{self.address[1]}")

    def wait_for_packet(self, timeout=0) -> tuple[bytes, tuple[str, int]] | None:
        ready, _, _ = select.select([self.dns_server], [], [], timeout)

        if ready:
            request, source_address = self.dns_server.recvfrom(65535)
            logger.info(
                f"Received packet from {source_address[0]}:{source_address[1]} with size {len(request)}"
            )
            logger.info(
                f"Packet content: {str(request)}... (truncated for readability)"
            )
            return request, source_address
        else:
            # logger.info("No packet received (timeout).")
            return None

    def send_dns_reply(self, response: DNSResponse, request: DNSRequest):
        self.dns_server.sendto(response.get_response(), request.get_source_address())

    def close(self):
        self.dns_server.close()
        logger.info("Server closed")
