import socket
from dns_request import DNSRequest
from dns_response import DNSResponse
from logger import logger
from dns_tunnel_server import DNSTunnelServer


class DNSClientSocket:
    def __init__(
        self,
        dns_tunnel_server: DNSTunnelServer,
        conn_id: int,
        dst_ip: str,
        dst_port: int,
    ):
        self.dns_tunnel_server = dns_tunnel_server
        self.dns_server_socket = dns_tunnel_server.dns_server
        self.conn_id = conn_id
        self.dst_ip = dst_ip
        self.dst_port = dst_port
        # self.sock.connect((dst_ip, dst_port))
        # self.sock.setblocking(False)  # For non-blocking/select use

    def send_conn_id_as_response(self, request: DNSRequest):
        respone = DNSResponse(str(self.conn_id).encode("utf-8"), request)
        logger.info(
            f"Sending connection ID {respone.get_response()} as response to {request.get_source_address()}"
        )
        self.dns_tunnel_server.send_dns_reply(respone, request)
        # self.send(respone.get_response(), request.get_source_address())

    def send_data_chunk_response(self, request: DNSRequest):
        response = DNSResponse(b"", request)
        self.dns_tunnel_server.send_dns_reply(response, request)

    def send(self, data: bytes, address: tuple[str, int]):
        a = self.dns_server_socket.sendto(data, (address[0], address[1]))
        print(f"Sent {a} bytes to {address[0]}:{address[1]}")
