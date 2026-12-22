import os
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import JSON, DateTime, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from .agents import IntakeAgent, TriageAgent, ResourceAgent, CoordinationAgent, gemini_enhance

DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1).replace("postgresql://", "postgresql+psycopg://", 1)
elif os.getenv("VERCEL"):
    # Serverless filesystem is temporary. Configure DATABASE_URL for durable shared records.
    DATABASE_URL = "sqlite:////tmp/signalaid-demo.db"
else:
    DATABASE_URL = "sqlite:///./signalaid.db"

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class IncidentRow(Base):
    __tablename__ = "incidents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="Reported")
    result: Mapped[dict] = mapped_column(JSON, nullable=False)

Base.metadata.create_all(engine)

STATUSES = {"Reported", "Under review", "Response coordinated", "Resolved"}

app = FastAPI(title="SignalAid AI API", version="0.2.0", description="Human-supervised emergency coordination prototype")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

class Incident(BaseModel):
    description: str = Field(min_length=8, max_length=2000)
    location: str = Field(min_length=2, max_length=240)
    incident_type: str = Field(default="Other", max_length=80)

class IncidentCreate(BaseModel):
    result: dict
    status: str = "Reported"

class StatusUpdate(BaseModel):
    status: str

def serialize(row: IncidentRow) -> dict:
    return {"id": row.id, "createdAt": row.created_at.isoformat(), "status": row.status, "result": row.result}

@app.get("/")
def root():
    return {"name": "SignalAid AI API", "status": "running", "docs": "/docs"}

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "signalaid-ai", "mode": "prototype", "database": "configured" if os.getenv("DATABASE_URL") else "temporary-demo-storage"}

@app.post("/api/analyze")
async def analyze(incident: Incident):
    report = incident.model_dump()
    intake = IntakeAgent().run(report)
    triage = TriageAgent().run(intake)
    resources = ResourceAgent().run(intake, triage)
    plan = CoordinationAgent().run(intake, triage, resources)
    result = {"incident": intake, "triage": triage, "recommended_resources": resources, "coordination_plan": plan, "human_review_required": True, "mode": "gemini-assisted" if os.getenv("GEMINI_API_KEY") else "demo-rules"}
    return await gemini_enhance(result, report)

@app.get("/api/incidents")
def list_incidents():
    with SessionLocal() as session:
        rows = session.scalars(select(IncidentRow).order_by(IncidentRow.created_at.desc()).limit(100)).all()
        return {"items": [serialize(row) for row in rows], "storage": "shared-database" if os.getenv("DATABASE_URL") else "temporary-demo-storage"}

@app.post("/api/incidents", status_code=201)
def create_incident(payload: IncidentCreate):
    if payload.status not in STATUSES:
        raise HTTPException(status_code=422, detail="Unsupported incident status")
    result = payload.result
    if not isinstance(result.get("incident"), dict) or not isinstance(result.get("triage"), dict):
        raise HTTPException(status_code=422, detail="Incident result is missing required analysis fields")
    row = IncidentRow(id=str(uuid4()), created_at=datetime.now(timezone.utc), status=payload.status, result=result)
    with SessionLocal() as session:
        session.add(row)
        session.commit()
        session.refresh(row)
        return serialize(row)

@app.patch("/api/incidents/{incident_id}")
def update_incident_status(incident_id: str, payload: StatusUpdate):
    if payload.status not in STATUSES:
        raise HTTPException(status_code=422, detail="Unsupported incident status")
    with SessionLocal() as session:
        row = session.get(IncidentRow, incident_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Incident not found")
        row.status = payload.status
        session.commit()
        session.refresh(row)
        return serialize(row)
