from src.core.interfaces.parser import IParser
from unstructured.partition.auto import partition
import io

class UnstructuredParser(IParser):
    async def parse(self, file_bytes: bytes) -> str:
        # Wrapped in a threadpool if the library is CPU intensive/sync
        elements = partition(file=io.BytesIO(file_bytes))
        return "\n".join([str(el) for el in elements])