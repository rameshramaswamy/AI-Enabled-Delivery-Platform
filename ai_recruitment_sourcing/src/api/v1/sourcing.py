from fastapi import APIRouter, BackgroundTasks, Depends
from src.intelligence.models.api import ShortlistRequest
import uuid

router = APIRouter(prefix="/v1/sourcing", tags=["Sourcing"])

# In-memory status store (Use Redis for multi-node prod)
JOB_STATUS = {}

@router.post("/async-shortlist")
async def start_sourcing_job(request: ShortlistRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    JOB_STATUS[job_id] = "processing"
    
    # Offload to background worker
    background_tasks.add_task(run_and_store_shortlist, job_id, request)
    
    return {"job_id": job_id, "status": "accepted"}

@router.get("/job/{job_id}")
async def get_job_status(job_id: str):
    return {"job_id": job_id, "status": JOB_STATUS.get(job_id, "not_found")}

async def run_and_store_shortlist(job_id, request):
    # Logic to run the service and save results to Postgres
    # update JOB_STATUS[job_id] = "completed"
    pass