# DNS Over SOCKS5 Tunneling Proxy

A proof-of-concept implementation of a **DNS Tunneling** mechanism that encapsulates TCP traffic within DNS queries (UDP/53) to bypass restrictive firewalls or captive portals. The system exposes a standard **SOCKS5** interface, allowing any compatible application (browsers, curl, SSH) to route traffic through the tunnel.

## 🚀 Key Features

* **Custom Protocol Encapsulation:** Implements a binary protocol over DNS queries/responses to handle reliable data transfer over UDP.
* **SOCKS5 Implementation:** Custom-built SOCKS5 server (RFC 1928) handling handshake (`0x05`), authentication methods, and connection requests (`CONNECT`).
* **Data Fragmentation:** Chunks large TCP streams into small payloads compatible with DNS packet size limits (EDNS0/standard limitations).
* **Traffic Masquerading:** Mimics legitimate DNS query structures to evade basic Deep Packet Inspection (DPI).
* **Concurrency:** Multi-threaded architecture to handle multiple tunneling sessions simultaneously.

## 🛠️ Architecture

The system consists of two main components:

1.  **Local Proxy Client (The Entrypoint):**
    * Listens on a local port (e.g., `1080`) implementing the SOCKS5 protocol.
    * Intercepts TCP data from the user application.
    * Encodes the data (Base32/Binary) and wraps it into hostname subdomains (e.g., `[encoded_data].tunnel.com`).
    * Sends these as DNS `A` or `TXT` queries to the upstream server.

2.  **DNS Authoritative Server (The Exit Node):**
    * Listens on UDP port 53.
    * Parses incoming queries and extracts the OpCodes (New Connection, Data, Poll).
    * Establishes actual TCP connections to the target destination (e.g., `google.com`).
    * Returns the response data encoded in DNS Resource Records (IP addresses or TXT records).

```text
[ Browser ] --(TCP/SOCKS5)--> [ Local Proxy ] --(DNS Queries/UDP)--> [ Fake DNS Server ] --(TCP)--> [ Internet ]