import base64
from enum import Enum
from math import log, radians
from scapy.layers.inet import IP, UDP
from scapy.layers.dns import DNS, DNSQR, DNSRR
from scapy.packet import Packet
from dns_client.data_chunker import DataChunker
from dns_client.dns_query import DNSQuery

from logger import logger
from shared.optcode import OPCODE


# <opcode>.<connid>.<chunk_idx>.<data>.<dst_ip>.<dst_port>.<domain>
class DNSClient:
    def __init__(self, server_domain: str = "crfttunnel.live", server_port: int = 8000):
        self.server_domain = server_domain
        self.server_port = server_port
        self.data_chunker = DataChunker(200)  # fixed typo
        self.conn_id: int | None = None

    def send_connection_request(self, address: str, port: int) -> int | None:
        logger.info(
            f"Sending connection request to {self.server_domain}:{self.server_port}"
        )

        dns_query = DNSQuery(
            opcode=OPCODE.NEW_CONN,
            conn_id="0",  # Assuming a new connection ID for each request
            chunk_idx="0",  # Initial chunk index
            data=b"",  # No data for connection request
            dst_ip=address,
            dst_port=port,
            domain=self.server_domain,
        )

        response = self.send_dns_query(dns_query)
        if response:
            logger.info("Connection request sent and response received.")
            conn_id = response.an.rdata[0].decode()
            logger.info(f"Response: {response.an.rdata}")
            self.set_conn_id(int(conn_id))
            return int(conn_id)
        else:
            logger.error("Failed to send connection request or receive response.")
            return None

    # <opcode>.<connid>.<chunk_idx>.<data>.<dst_ip>.<dst_port>.<domain>
    def send_data(self, data: bytes):
        dns_query = DNSQuery(
            opcode=OPCODE.DATA_SEND,
            conn_id=str(self.conn_id),
            chunk_idx="0",
            data=data,
            dst_ip="0.0.0.0",
            dst_port=0,
            domain=self.server_domain,
        )
        self.send_dns_query(dns_query)

    def poll(self) -> bytes | None:
        all_data = bytearray()
        while True:
            data = self.__poll_chunk()
            if data is None or data == b"":
                break
            all_data.extend(data)
        return bytes(all_data)

    def __poll_chunk(self) -> bytes:
        dns_query = DNSQuery(
            opcode=OPCODE.DATA_POLL,
            conn_id=str(self.conn_id),
            chunk_idx="0",
            data=b"",
            dst_ip="0.0.0.0",
            dst_port=0,
            domain=self.server_domain,
        )

        response = self.send_dns_query(dns_query)

        logger.info(f"Polling for data from DNS server {response}")
        try:
            if response and response.an is not None:
                data = response.an.rdata[0]
                if data and data != b"\0":
                    return bytes.fromhex(data.decode())
        except Exception as e:
            logger.error(f"Error processing DNS response: {e}")

        return b""

    def send_dns_query(self, dns_query: DNSQuery) -> Packet:
        # Use the send method of DNSQuery to send itself
        answer = dns_query.send()

        if answer:
            return DNS(answer["Raw"].load)
        else:
            logger.error("Failed to receive a valid DNS response.")
            # Return a minimal DNS object to match the return type
            return None

    def set_conn_id(self, conn_id: int):
        self.conn_id = conn_id
