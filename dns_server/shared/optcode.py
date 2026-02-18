from enum import Enum


class OPCODE(Enum):
    NEW_CONN = "0"  # New connection request
    DATA_SEND = "1"  # Data send request
    DATA_POLL = "2"  # Data poll request
    CONN_CLOSE = "3"  # Connection close request
