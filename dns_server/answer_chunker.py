class AnswerChunker:
    def __init__(self):
        self.answers: dict[int, list[bytes]] = {}

    def add_answer(self, conn_id: int, answer: bytes):
        if conn_id not in self.answers:
            self.answers[conn_id] = []
        self.answers[conn_id].append(answer)

    def get_answer(self, conn_id: int):
        if conn_id in self.answers:
            answers = self.answers[conn_id]
            self.answers[conn_id] = []
            return b"".join(answers)
        return b""
