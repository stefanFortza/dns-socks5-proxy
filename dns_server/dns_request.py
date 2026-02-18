from math import log
from logger import logger
from scapy.layers.dns import DNS, DNSQR
from query_parser import DNSQueryParser


# <opcode>.<connid>.<chunk_idx>.<data>.<dst_ip>.<dst_port>.<domain>
class DNSRequest:
    def __init__(self, request: bytes, source_address: tuple[str, int]):
        self.request = request
        self.dns_packet = DNS(request).getlayer(DNS)
        self.source_address = source_address

        self.query_parser = DNSQueryParser(self.get_query())

    def get_parsed_query(self):
        return self.query_parser.parse()

    def get_query(self):
        if self.dns_packet is None:
            return ""

        rrname: bytes = self.dns_packet[DNSQR].qname
        rrname_str: str = rrname.decode("utf-8")
        return rrname_str

    def get_id(self):
        if self.dns_packet is None:
            return ""

        return self.dns_packet[DNS].id

    def get_qd(self):
        if self.dns_packet is None:
            return ""

        return DNS(self.request).qd

    def get_source_address(self):
        return self.source_address

    def __get_domain_as_str(self):
        if self.dns_packet is None:
            return ""
        return str(self.dns_packet[DNSQR].qname, encoding="utf-8")
