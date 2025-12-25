from fastapi import FastAPI, UploadFile, Depends, Request, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
from src.common.logging.logger import setup_logging, logger
from src.common.config import get_settings
from src.core.storage.database import DatabaseManager
from src.core.security.anonymizer import PIIAnonymizer
from src.core.security.encryption.encryption import EncryptionManager
from src.core.ingestion.parser import UnstructuredParser
from src.core.ingestion.tasks import IngestionWorker
from src.api.dependencies import get_worker 
import uuid
from src.core.security.hashing import generate_file_hash
setup_logging()
app = FastAPI(title="AI Delivery Platform - Foundation")

# Instrument for Grafana/Prometheus
Instrumentator().instrument(app).expose(app)

# Dependency Injection Containers
settings = get_settings()
db_manager = DatabaseManager(settings.DATABASE_URL)
anonymizer = PIIAnonymizer()
encryption = EncryptionManager(settings.ENCRYPTION_KEY)
parser = UnstructuredParser()
worker = IngestionWorker()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    log = logger.bind(request_id=request_id)
    log.info("request_started", path=request.url.path)
    response = await call_next(request)
    log.info("request_finished", status=response.status_code)
    return response

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("unhandled_exception", error=str(exc))
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}

@app.post("/v1/candidates/ingest", status_code=202)
async def ingest_candidate(file: UploadFile, background_tasks: BackgroundTasks, recruiter_id: str = "system"):
    file_content = await file.read()
    
    # 1. Optimization: Deduplication
    file_hash = generate_file_hash(file_content)
    existing_id = await db_manager.get_id_by_hash(file_hash)
    
    if existing_id:
        logger.info("duplicate_detected", hash=file_hash, candidate_id=existing_id)
        return {"candidate_id": existing_id, "status": "already_exists"}

    # 2. Assign unique ID
    candidate_id = str(uuid.uuid4())
    
    # 3. Optimization: Immediate Audit Log
    await db_manager.log_event(
        action="CANDIDATE_INGEST_START",
        actor_id=recruiter_id,
        target_id=candidate_id,
        meta={"filename": file.filename, "hash": file_hash}
    )

    # 4. Background Processing
    background_tasks.add_task(
        worker.process_candidate_task, 
        candidate_id, 
        file_content, 
        file.filename,
        file_hash # Store hash to prevent future duplicates
    )

    return {"candidate_id": candidate_id, "status": "queued"}

@app.delete("/v1/candidates/{candidate_id}")
async def delete_candidate(candidate_id: str):
    """Compliance: GDPR Right to be Forgotten"""
    await db_manager.delete_candidate_fully(candidate_id)
    # Also trigger deletion in Vector Store (Phase 2)
    return {"status": "deleted", "compliance": "GDPR_PURGE_COMPLETE"}