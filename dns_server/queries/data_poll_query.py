from queries.base_query import BaseQuery
from shared.optcode import OPCODE


class DataPollQuery(BaseQuery):
    def __init__(self, query: str):
        super().__init__(opcode=OPCODE.DATA_POLL)
        self.query = query

        # 0.1.
        splited_query = self.query.split(".")[:-1]
        self.conn_id = int(splited_query[-1])

    def __str__(self):
        return f"DataPollQuery(conn_id={self.conn_id})"
