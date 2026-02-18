# TCP Server
import select
import socket
from logger import logger
from struct import pack, unpack


#
# Constants
#
"""Version of the protocol"""
# PROTOCOL VERSION 5
VER = b"\x05"
"""Method constants"""
# '00' NO AUTHENTICATION REQUIRED
M_NOAUTH = b"\x00"
# 'FF' NO ACCEPTABLE METHODS
M_NOTAVAILABLE = b"\xff"
"""Command constants"""
# CONNECT '01'
CMD_CONNECT = b"\x01"
"""Address type constants"""
# IP V4 address '01'
ATYP_IPV4 = b"\x01"
# DOMAINNAME '03'
ATYP_DOMAINNAME = b"\x03"

server_sock5 = socket.socket(
    socket.AF_INET, socket.SOCK_STREAM, proto=socket.IPPROTO_TCP
)

port = 10000
adresa = "localhost"
server_address = (adresa, port)
server_sock5.bind(server_address)
logger.info("Serverul a pornit pe %s si portnul portul %d", adresa, port)
server_sock5.listen()


def main():

    logger.info("Asteptam conexiui...")
    browser_sock5, address = server_sock5.accept()
    logger.info("Handshake cu %s", address)

    # time.sleep(2)
    data = browser_sock5.recv(1024)
    logger.info('Content primit: "%s"', data)
    browser_sock5.send(VER + M_NOAUTH)

    data = browser_sock5.recv(1024)

    domain_name_size = data[4]
    domain_name = data[5 : 5 + domain_name_size]

    logger.info("Domain name: %s", domain_name)

    port = data[-2:]
    port = unpack(">H", port)[0]
    print(port)

    socket_dst = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    socket_dst.connect((domain_name, port))

    rep = b"\x00"
    bnd = socket.inet_aton(socket_dst.getsockname()[0])
    bnd += pack(">H", socket_dst.getsockname()[1])
    bnd = b"\x00" + b"\x00" + b"\x00" + b"\x00" + b"\x00" + b"\x00"
    reply = VER + rep + b"\x00" + ATYP_IPV4 + bnd
    browser_sock5.send(reply)

    while True:
        reader, _, _ = select.select([browser_sock5, socket_dst], [], [], 1)
        if not reader:
            continue
        for sock in reader:
            data = sock.recv(3000)
            if not data:
                return
            if sock is socket_dst:
                browser_sock5.send(data)
            else:
                socket_dst.send(data)
    try:
        while True:

            data = browser_sock5.recv(1024)

            # domain_name_size = data[4]
            # domain_name = data[5 : 5 + domain_name_size]

            # port = data[-2:]
            # print(port)

            # logger.info("Domain name: %s", domain_name)
            # # logger.info("Port %d", port)

            logger.info('Content primit: "%s"', data)
            socket_dst.send(data)

            # browser_sock5.close()
    except KeyboardInterrupt:
        while True:
            reader, _, _ = select.select([browser_sock5, socket_dst], [], [], 1)
            if not reader:
                continue
            for sock in reader:
                data = sock.recv(3000)
                if not data:
                    return
                if sock is socket_dst:
                    browser_sock5.send(data)
                else:
                    socket_dst.send(data)

        data = socket_dst.recv(3000)
        print(data)
        browser_sock5.send(data)

        logger.info("Closing server...")
        server_sock5.close()
        browser_sock5.close()


try:
    main()
except KeyboardInterrupt:
    server_sock5.close()
