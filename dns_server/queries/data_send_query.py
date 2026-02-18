from venv import logger
from queries.base_query import BaseQuery
from shared.optcode import OPCODE
import ast


# <opcode>.<connid>.<data>
class DataSendQuery(BaseQuery):
    def __init__(self, query: str):
        super().__init__(OPCODE.DATA_SEND)
        self.query = query
        split_query = query.split(".")
        self.conn_id = int(split_query[1])
        self.data = self.get_data_bytes_from_query()

    def __str__(self):
        return f"DataSendQuery(opcode={self.opcode}, conn_id={self.conn_id}, data={self.data})"

    # if len(parts) > 2 and parts[2].startswith("b'"):
    #     data_bytes = ast.literal_eval(parts[2])
    #     print(type(data_bytes))  # <class 'bytes'>
    #     print(data_bytes)
    def get_data_bytes_from_query(self):
        split_query = self.query.split(".", maxsplit=2)
        logger.info(f"Split query: {split_query}")
        hex_data = split_query[2] if len(split_query) > 2 else ""
        # Remove all dots (not just trailing)
        hex_data = hex_data.replace(".", "")
        return bytes.fromhex(hex_data.replace(" ", ""))
