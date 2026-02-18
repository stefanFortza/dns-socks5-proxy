from encodings.punycode import T
from proxy_local_server import ProxyLocalServer
from signal import signal, SIGINT, SIGTERM
from exit_status import ExitStatus
from threading import Thread
from constants import *


def main():
    proxy_server = ProxyLocalServer()
    proxy_server.bind_port()

    exit_status = ExitStatus()

    signal(SIGINT, exit_status.handler)
    signal(SIGTERM, exit_status.handler)
    while not exit_status.get_status():
        # if activeCount() > MAX_THREADS:
        #     sleep(3)
        # continue
        #     wrapper, _ = new_socket.accept()
        #     wrapper.setblocking(1)
        new_browser_socks5_client = proxy_server.accept_connection()
        recv_thread = Thread(target=new_browser_socks5_client.run)
        recv_thread.start()

    proxy_server.close()


if __name__ == "__main__":
    main()
