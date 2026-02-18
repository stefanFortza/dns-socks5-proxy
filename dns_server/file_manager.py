from math import log
from logger import logger


class FileManager:
    def __init__(self) -> None:
        self.open_files_cache: dict[str, list[bytes]] = {}

    def get_file_chunk(self, file_name: str, chunk_idx: int) -> bytes:
        if not self.__is_file_cached(file_name):
            err = self.__read_file_in_cache(file_name)
            if err is not None:
                logger.error(err)
                return b""

        if chunk_idx >= len(self.open_files_cache[file_name]):
            logger.info(f"Getting: EOF for {file_name} with index {chunk_idx}")
            return b"\0"

        # logger.info(f"Getting: {self.open_files_cache[file_name][chunk_idx]}")

        return self.open_files_cache[file_name][chunk_idx]

    def __is_file_cached(self, file_name: str) -> bool:
        return self.open_files_cache.get(file_name) is not None

    def __read_file_in_cache(self, file_name: str) -> None | str:
        if file_name not in self.open_files_cache:
            try:
                with open(file_name, "rb") as f:
                    self.open_files_cache[file_name] = (
                        self.__split_file_content_in_chunks(f.read())
                    )
            except:
                return "File not found"

    def __split_file_content_in_chunks(self, file_content: bytes) -> list[bytes]:
        return [file_content[i : i + 255] for i in range(0, len(file_content), 255)]
