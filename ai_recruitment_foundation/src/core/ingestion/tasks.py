from src.core.ingestion.parser import UnstructuredParser
from src.core.security.anonymizer import PIIAnonymizer
from src.core.storage.database import DatabaseManager
from src.common.logging.logger import logger
import asyncio

class IngestionWorker:
    def __init__(self, parser: UnstructuredParser, anonymizer: PIIAnonymizer, db: DatabaseManager):
        self.parser = parser
        self.anonymizer = anonymizer
        self.db = db

    async def process_candidate_task(self, candidate_id: str, file_bytes: bytes, original_filename: str):
        """Background worker logic to handle heavy CPU tasks"""
        try:
            # 1. Parsing
            content = await self.parser.parse(file_bytes)
            
            # 2. Anonymization
            masked_content = self.anonymizer.anonymize_text(content)
            
            # 3. Persistence with TTL (e.g., 2 years)
            await self.db.save_candidate(
                candidate_id=candidate_id,
                masked_data={"content": masked_content, "filename": original_filename},
                encrypted_uri=f"vault://{candidate_id}" # Mocked Vault URI
            )
            logger.info("ingestion_task_complete", candidate_id=candidate_id)
        except Exception as e:
            logger.error("ingestion_task_failed", candidate_id=candidate_id, error=str(e))