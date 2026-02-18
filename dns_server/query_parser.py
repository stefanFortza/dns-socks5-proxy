from unittest.mock import Base
from scapy.all import Enum
from queries.new_conn_query import BaseQuery, NewConnQuery
from queries.data_poll_query import DataPollQuery
from shared.optcode import OPCODE
from queries.data_send_query import DataSendQuery


# <opcode>.<connid>.<chunk_idx>.<data>.<dst_ip>.<dst_port>.<domain>
class DNSQueryParser:
    def __init__(self, query):
        self.query = query

    def parse(self) -> BaseQuery:
        splited_query = self.query.split(".")
        opcode = splited_query[0]

        if opcode == OPCODE.NEW_CONN.value:
            return NewConnQuery(query=self.query)
        elif opcode == OPCODE.DATA_SEND.value:
            return DataSendQuery(query=self.query)
        elif opcode == OPCODE.DATA_POLL.value:
            return DataPollQuery(query=self.query)

        return BaseQuery(opcode=OPCODE.NEW_CONN)
