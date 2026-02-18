from venv import logger
from queries.base_query import BaseQuery
from shared.optcode import OPCODE


class NewConnQuery(BaseQuery):
    connection_id_counter = 1

    def __init__(self, query: str):
        super().__init__(opcode=OPCODE.NEW_CONN)

        self.conn_id = NewConnQuery.connection_id_counter
        NewConnQuery.connection_id_counter += 1

        self.query = query

        # 0.old.fmi.unibuc.ro.80.
        splited_query = self.query.split(".")[:-1]
        port = int(splited_query[-1])

        splited_query.pop()
        splited_query = splited_query[1:]

        self.destination_ip = ".".join(splited_query)
        self.destination_port = port
