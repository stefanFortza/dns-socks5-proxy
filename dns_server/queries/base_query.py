from shared.optcode import OPCODE


class BaseQuery:

    def __init__(self, opcode: OPCODE):
        self.opcode = opcode

    def process(self):
        raise NotImplementedError("Subclasses must implement this method.")
