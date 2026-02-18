from enum import Enum


class OPCODE(Enum):
    # <opcode>.<dst_ip>.<dst_port>
    NEW_CONN = "0"  # New connection request
    # <opcode>.<connid>.<data>
    DATA_SEND = "1"  # Data send request
    DATA_POLL = "2"  # Data poll request
    CONN_CLOSE = "3"  # Connection close request
