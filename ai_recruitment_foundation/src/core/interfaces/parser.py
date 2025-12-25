from abc import ABC, abstractmethod

class IParser(ABC):
    @abstractmethod
    async def parse(self, file_bytes: bytes) -> str:
        pass