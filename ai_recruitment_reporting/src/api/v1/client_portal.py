from fastapi import APIRouter, Depends, HTTPException
from typing import List
from src.reporting.models.reports import WeeklyClientReport
from src.reporting.services.report_orchestrator import ReportOrchestrator

router = APIRouter(prefix="/v1/portal", tags=["Client Portal"])

@router.get("/dashboard/{job_id}", response_model=WeeklyClientReport)
async def get_latest_dashboard_data(job_id: str, orchestrator: ReportOrchestrator = Depends()):
    """
    Returns the most recent metrics and narrative for the client dashboard.
    """
    report = await orchestrator.db.get_latest_report(job_id)
    if not report:
        raise HTTPException(status_code=404, detail="No data available for this role yet.")
    return report

@router.get("/reports/{job_id}/history", response_model=List[WeeklyClientReport])
async def get_report_history(job_id: str, orchestrator: ReportOrchestrator = Depends()):
    """
    Returns a history of all weekly reports for the client to download/view.
    """
    return await orchestrator.db.get_all_reports_for_job(job_id)

@router.get("/dashboard/{job_id}/alerts")
async def get_role_alerts(job_id: str, orchestrator: FinalReportOrchestrator = Depends()):
    """
    Specifically surfaces HIGH RISK roles and delivery blockers.
    Used for the 'Critical Updates' section of the Next.js dashboard.
    """
    data = await orchestrator.generate_full_intelligence_report(job_id, "ClientName")
    if data['risk'].level == RiskLevel.HIGH:
        return {
            "is_critical": True,
            "title": "Delivery Pipeline Stalled",
            "reason": data['risk'].factors,
            "action_required": "Review salary benchmarking or adjust requirements."
        }
    return {"is_critical": False}