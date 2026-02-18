import base64
from math import log
import select
from dns_tunnel_server import DNSTunnelServer
from dns_request import DNSRequest
from file_manager import FileManager
from logger import logger
from dns_response import DNSResponse
from query_parser import DNSQueryParser, DataPollQuery, NewConnQuery, DataSendQuery
import socket
from destination_socket import DestinationSocket
from dns_client_socket import DNSClientSocket
from answer_chunker import AnswerChunker

file_manager = FileManager()
dns_tunnel_server = DNSTunnelServer(("0.0.0.0", 8000))
dns_tunnel_server.bind()

answer_chunker = AnswerChunker()
active_destionation_sockets: dict[int, DestinationSocket] = {}
dns_client_sockets: dict[int, DNSClientSocket] = {}
destination_buffers: dict[int, bytearray] = {}


# Thread target for handling a new TCP connection
def handle_new_conn_query(
    query: NewConnQuery, source_address: tuple[str, int], dns_request: DNSRequest
):
    logger.info(
        f"New connection request: {query.destination_ip}:{query.destination_port} with conn_id {query.conn_id}"
    )
    destination_socket = DestinationSocket(
        query.conn_id, query.destination_ip, query.destination_port
    )

    active_destionation_sockets[destination_socket.conn_id] = destination_socket

    dns_client_socket = DNSClientSocket(
        dns_tunnel_server, query.conn_id, source_address[0], source_address[1]
    )

    dns_client_socket.send_conn_id_as_response(dns_request)

    dns_client_sockets[destination_socket.conn_id] = dns_client_socket


def handle_data_send_query(
    query: DataSendQuery, source_address: tuple[str, int], dns_request: DNSRequest
):
    logger.info(query)
    if query.data != b"":
        try:
            dns_client_sockets[query.conn_id].send_data_chunk_response(dns_request)
        except:
            return
        answer_chunker.add_answer(query.conn_id, query.data)
        return

    destination_socket = active_destionation_sockets.get(query.conn_id)
    if destination_socket is None:
        logger.error(
            f"Connection ID {query.conn_id} not found in active destination sockets."
        )
        return

    data = answer_chunker.get_answer(query.conn_id)

    if not data:
        logger.info(f"No data available for conn_id {query.conn_id}")
        dns_client_sockets[query.conn_id].send_data_chunk_response(dns_request)
        return

    destination_socket.send(data)
    logger.info(f"Sent data to conn_id {query.conn_id}: {data} from {source_address}")
    dns_client_sockets[query.conn_id].send_data_chunk_response(dns_request)


def handle_data_poll_query(
    query: DataPollQuery, source_address: tuple[str, int], dns_request: DNSRequest
):
    logger.info(f"Data poll request for conn_id {query.conn_id} from {source_address}")

    destination_socket = active_destionation_sockets.get(query.conn_id)
    if destination_socket is None:
        logger.error(
            f"Connection ID {query.conn_id} not found in active destination sockets."
        )
        return

    data = destination_buffers.get(query.conn_id, bytearray())
    if data:
        # Take the first 62 bytes
        chunk = data[:124]
        # Encode as hex
        hex_chunk = chunk.hex().encode("utf-8")
        # Remove the sent bytes from the buffer
        destination_buffers[query.conn_id] = data[124:]
        # Send the hex-encoded chunk in the DNS response
        dns_response = DNSResponse(hex_chunk, dns_request)
        dns_tunnel_server.send_dns_reply(dns_response, dns_request)
        logger.info(
            f"Sent {len(chunk)} bytes (hex-encoded) for conn_id {query.conn_id}: {hex_chunk} to {source_address}"
        )
    else:
        logger.info(f"No data available for conn_id {query.conn_id}")
        dns_response = DNSResponse(b"", dns_request)
        # Send an empty response if no data is available
        dns_tunnel_server.send_dns_reply(dns_response, dns_request)


try:
    while True:
        # request, source_address = dns_tunnel_server.wait_for_packet()
        result = dns_tunnel_server.wait_for_packet()

        if result is not None:
            request, source_address = result

            dns_request = DNSRequest(request, source_address)
            logger.info(f"Received DNS request for: {dns_request.get_query()}")

            # Parse the DNS query and get a dict
            parsed_query = dns_request.get_parsed_query()
            if isinstance(parsed_query, NewConnQuery):
                handle_new_conn_query(
                    parsed_query, dns_request.get_source_address(), dns_request
                )
            elif isinstance(parsed_query, DataSendQuery):
                handle_data_send_query(
                    parsed_query, dns_request.get_source_address(), dns_request
                )
            elif isinstance(parsed_query, DataPollQuery):
                handle_data_poll_query(
                    parsed_query, dns_request.get_source_address(), dns_request
                )

        ready_to_read, _, _ = select.select(
            active_destionation_sockets.values(), [], [], 0
        )

        for destination_socket in ready_to_read:
            try:
                data = destination_socket.recv(4096)
                if data:
                    logger.info(
                        f"Received data from conn_id {destination_socket.conn_id}: {data}"
                    )
                    # Store data in the buffer for this connection
                    buf = destination_buffers.setdefault(
                        destination_socket.conn_id, bytearray()
                    )
                    buf.extend(data)
                else:
                    # Handle closed connection if needed
                    pass
            except Exception as e:
                logger.error(
                    f"Error receiving data from conn_id {destination_socket.conn_id}: {e}"
                )
                destination_socket.close()
                del active_destionation_sockets[destination_socket.conn_id]
                destination_buffers.pop(destination_socket.conn_id, None)

        # # sock is your TCP socket
        # ready_to_read, _, _ = select.select(
        #     [sock], [], [], timeout
        # )  # timeout in seconds (e.g., 0.5)
        # if ready_to_read:
        #     data = sock.recv(4096)
        #     # process data
        # else:
        #     # No data available within timeout
        #     pass

        # logger.info(destination_socket.recv(4096))

        # opcode = parsed_query["opcode"]
        # conn_id = parsed_query["connid"]
        # if opcode == "0":  # NEW_CONN
        #     dst_ip = parsed_query["dst_ip"]
        #     dst_port = parsed_query["dst_port"]
        #     # Start a new thread for the TCP connection
        #     thread = threading.Thread(
        #         target=handle_new_tcp_connection, args=(conn_id, dst_ip, dst_port)
        #     )
        #     thread.start()
        #     # Optionally, send an ACK response here
        # elif opcode == "1":  # DATA_SEND
        #     data = parsed_query["data"].encode()
        #     tcp_sock = connection_map.get(conn_id)
        #     if tcp_sock:
        #         tcp_sock.sendall(data)
        #         logger.info(f"Sent data to TCP connection {conn_id}")
        #     # Optionally, send an ACK response here
        # elif opcode == "2":  # DATA_POLL
        #     tcp_sock = connection_map.get(conn_id)
        #     if tcp_sock:
        #         try:
        #             tcp_sock.settimeout(0.1)
        #             data = tcp_sock.recv(4096)
        #         except socket.timeout:
        #             data = b""
        #         # Send data back in DNS response
        #         dns_response = DNSResponse(data, dns_request)
        #         dns_tunnel_server.send_dns_reply(dns_response, dns_request)
        # elif opcode == "3":  # CONN_CLOSE
        #     tcp_sock = connection_map.pop(conn_id, None)
        #     if tcp_sock:
        #         tcp_sock.close()
        #         logger.info(f"Closed TCP connection {conn_id}")
        #     # Optionally, send an ACK response here
        # else:
        #     logger.warning(f"Unknown opcode: {opcode}")

except KeyboardInterrupt:
    dns_tunnel_server.close()
    # Close all TCP sockets
    for sock in active_destionation_sockets.values():
        sock.close()
    logger.info("Server shutdown and all TCP connections closed.")
