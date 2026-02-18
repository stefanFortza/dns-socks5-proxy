from dataclasses import dataclass
import logging
from tabnanny import verbose
from scapy.layers.inet import IP, UDP
from scapy.layers.dns import DNS, DNSQR
from scapy.packet import Packet
from scapy.all import sr1
from dns_client.data_chunker import DataChunker
import base64

from shared.optcode import OPCODE


@dataclass
class DNSQuery:
    opcode: OPCODE
    conn_id: str
    chunk_idx: str
    data: bytes
    dst_ip: str
    dst_port: int
    domain: str

    def send(
        self, server_domain: str = "crfttunnel.live", server_port: int = 8000
    ) -> Packet | None:
        if len(self.data) > 31:
            return self.__send_opcode_data_send()

        # Construct the DNS query name as per the protocol
        if self.opcode == OPCODE.NEW_CONN:
            qname = f"{self.opcode.value}.{self.dst_ip}.{self.dst_port}"

        # <opcode>.<connid>.<data>
        elif self.opcode == OPCODE.DATA_SEND:
            qname = f"{self.opcode.value}.{self.conn_id}.{self.data.hex()}"
        # <opcode>.<connid>.
        elif self.opcode == OPCODE.DATA_POLL:
            qname = f"{self.opcode.value}.{self.conn_id}."
        else:
            qname = f"{self.opcode.value}.{self.conn_id}.{self.chunk_idx}.{self.data}{self.dst_ip}.{self.dst_port}"

        ip = IP(dst=server_domain)
        transport = UDP(dport=server_port, sport=12345)
        dns = DNS(rd=1)
        dns_query = DNSQR(qname=qname, qtype=16, qclass=1)
        dns.qd = dns_query
        answer = sr1(ip / transport / dns, timeout=1, verbose=False)
        return answer

    def __send_opcode_data_send(self) -> Packet | None:
        data_chuncker = DataChunker(31)
        data_chunks = data_chuncker.chunk_data(self.data)
        for idx, chunk in enumerate(data_chunks):
            dns_query = DNSQuery(
                opcode=OPCODE.DATA_SEND,
                conn_id=self.conn_id,
                chunk_idx=str(idx),
                data=chunk,
                dst_ip=self.dst_ip,
                dst_port=self.dst_port,
                domain=self.domain,
            )
            response = dns_query.send()
        # Send eof data chunk
        dns_query = DNSQuery(
            opcode=OPCODE.DATA_SEND,
            conn_id=self.conn_id,
            chunk_idx=str(len(data_chunks)),
            data=b"",  # EOF chunk
            dst_ip=self.dst_ip,
            dst_port=self.dst_port,
            domain=self.domain,
        )
        response = dns_query.send()
        # if response is None:
        #     return None
