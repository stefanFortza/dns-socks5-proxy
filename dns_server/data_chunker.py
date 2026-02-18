class DataChunker:
    def __init__(self, chunk_size: int):
        self.chunk_size = chunk_size

    def chunk_data(self, data: bytearray) -> list[bytearray]:
        """Splits the data into chunks of specified size."""
        return [
            data[i : i + self.chunk_size] for i in range(0, len(data), self.chunk_size)
        ]
