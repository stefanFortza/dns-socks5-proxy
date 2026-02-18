from scapy.layers.dns import DNS, DNSRR
from dns_request import DNSRequest
import base64
from logger import logger


class DNSResponse:
    def __init__(self, response: bytes, dns_request: DNSRequest):
        # Properly format TXT data - DNS TXT records expect a list of strings
        # Each string should be less than 255 characters
        # txt_data = base64.b64encode(response)
        logger.info(f"Response: {response}")
        txt_data = response

        # Create a TXT DNS Resource Record
        self.dns_reply = DNSRR(
            rrname=dns_request.get_query(),
            type="TXT",  # Use string name instead of number
            # type="A",  # Use string name instead of number
            rclass=1,
            ttl=300,
            # Format TXT records correctly - as a quoted string
            # rdata=f'"{txt_data[:10]}"',
            # rdata=txt_data[:255],  # Limit to 255 characters
            rdata=txt_data,
        )

        # Create proper DNS response
        self.dns_response = DNS(
            id=dns_request.get_id(),
            qr=1,  # This is a response
            aa=1,  # Authoritative answer
            ra=1,  # Recursion available
            rcode=0,  # No error
            qd=dns_request.get_qd(),
            an=self.dns_reply,
        )
        print(f"DNS Response: {self.dns_response.summary()}")

    def get_response(self) -> bytes:
        return bytes(self.dns_response)
