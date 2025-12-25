from fastapi import FastAPI
from src.api.v1.ingestion import router as ingestion_router
from ai_recruitment_sourcing.src.api.v1.sourcing import router as sourcing_router 

app = FastAPI(title="AI Delivery Platform")

# Register Routers from different modules
app.include_router(ingestion_router)
app.include_router(sourcing_router)