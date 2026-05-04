"""
MARKESTATE — FastAPI Backend
Run with: uvicorn main:app --reload
"""

import uuid
from typing import Any, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from orchestrator import Orchestrator
from agents import (
    IngestionAgent, ClusteringAgent, PersonaAgent,
    ChannelAgent, StrategyAgent, ContentAgent, CampaignAgent, AnalyticsAgent,
)


app = FastAPI(title="MARKESTATE API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job store
jobs: dict[str, dict[str, Any]] = {}

STEP_KEYS = [
    "ingestion", "clustering", "persona",
    "channel", "strategy", "content", "campaign", "analytics", "visualization",
]

# Health
@app.get("/health")
def health():
    return {"status": "ok", "service": "MARKESTATE API"}

# Pipeline endpoints
def _run_pipeline_bg(job_id: str, file_bytes: bytes, filename: str, weeks: int):
    """Background task — runs full orchestrator and writes to jobs store."""

    def on_status(step_key: str, step_idx: int, message: str):
        jobs[job_id].update({
            "status":       "running",
            "current_step": step_idx,
            "step_key":     step_key,
            "step_message": message,
        })

    try:
        result = Orchestrator().run(file_bytes, filename, weeks, on_status)
        jobs[job_id].update({
            "status":       "completed",
            "current_step": len(STEP_KEYS) - 1,
            "step_message": "All agents completed successfully.",
            "result":       result,
        })
    except Exception as e:
        jobs[job_id].update({
            "status":  "failed",
            "message": str(e),
        })


@app.post("/pipeline/run")
async def pipeline_run(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    weeks: int = 8,
):
    job_id     = str(uuid.uuid4())
    file_bytes = await file.read()
    jobs[job_id] = {
        "status":       "queued",
        "current_step": -1,
        "step_key":     "",
        "step_message": "Pipeline queued.",
        "result":       None,
    }
    background_tasks.add_task(_run_pipeline_bg, job_id, file_bytes, file.filename, weeks)
    return {"job_id": job_id, "status": "queued", "message": "Pipeline started."}


@app.get("/pipeline/status/{job_id}")
def pipeline_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    j = jobs[job_id]
    return {
        "job_id":        job_id,
        "status":        j["status"],
        "current_step":  j["current_step"],
        "step_key":      j.get("step_key", ""),
        "step_message":  j.get("step_message", ""),
        "total_steps":   len(STEP_KEYS),
        "message":       j.get("message", ""),
    }


@app.get("/pipeline/result/{job_id}")
def pipeline_result(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    j = jobs[job_id]
    if j["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Job not complete — status: {j['status']}")
    return j["result"]


# Individual agent endpoints

@app.post("/agents/ingest")
async def agent_ingest(file: UploadFile = File(...)):
    file_bytes = await file.read()
    units = IngestionAgent().run(file_bytes, file.filename)
    return {"units": units, "row_count": len(units)}


class ClusterRequest(BaseModel):
    units: list

@app.post("/agents/cluster")
def agent_cluster(body: ClusterRequest):
    clusters = ClusteringAgent().run(body.units)
    return {"clusters": clusters}


class PersonaRequest(BaseModel):
    clusters: list

@app.post("/agents/persona")
def agent_persona(body: PersonaRequest):
    personas = PersonaAgent().run(body.clusters)
    return {"personas": personas}


class ChannelRequest(BaseModel):
    personas: list
    units: Optional[list] = None
    location: Optional[str] = "Cairo"

@app.post("/agents/channel")
def agent_channel(body: ChannelRequest):
    report = ChannelAgent().run(body.personas, units=body.units)
    return report


class StrategyRequest(BaseModel):
    personas: list
    market_report: dict

@app.post("/agents/strategy")
def agent_strategy(body: StrategyRequest):
    strategies = StrategyAgent().run(body.personas, body.market_report)
    return {"strategies": strategies}


class ContentRequest(BaseModel):
    strategies: list
    personas: list
    market_report: Optional[dict] = None
    units: Optional[list] = None

@app.post("/agents/content")
def agent_content(body: ContentRequest):
    kits = ContentAgent().run(
        body.strategies,
        body.personas,
        body.market_report,
        body.units,
    )
    return {"content_kits": kits}


class CampaignRequest(BaseModel):
    strategies: list
    units: list
    weeks: int = 8

@app.post("/agents/campaign")
def agent_campaign(body: CampaignRequest):
    plan = CampaignAgent().run(body.strategies, body.units, body.weeks)
    return plan


class AnalyticsRequest(BaseModel):
    campaign_plan: dict
    units: list

@app.post("/agents/analytics")
def agent_analytics(body: AnalyticsRequest):
    result = AnalyticsAgent().run(body.campaign_plan, body.units)
    return result