import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .agents import IntakeAgent, TriageAgent, ResourceAgent, CoordinationAgent, gemini_enhance
app=FastAPI(title="SignalAid AI API",version="0.1.0",description="Human-supervised emergency coordination prototype")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=False,allow_methods=["*"],allow_headers=["*"])
class Incident(BaseModel):
 description:str=Field(min_length=8,max_length=2000)
 location:str=Field(min_length=2,max_length=240)
 incident_type:str=Field(default="Other",max_length=80)
@app.get("/")
def root(): return {"name":"SignalAid AI API","status":"running","docs":"/docs"}
@app.get("/api/health")
def health(): return {"status":"ok","service":"signalaid-ai","mode":"prototype"}
@app.post("/api/analyze")
async def analyze(incident:Incident):
 report=incident.model_dump(); intake=IntakeAgent().run(report); triage=TriageAgent().run(intake); resources=ResourceAgent().run(intake,triage); plan=CoordinationAgent().run(intake,triage,resources)
 result={"incident":intake,"triage":triage,"recommended_resources":resources,"coordination_plan":plan,"human_review_required":True,"mode":"gemini-assisted" if os.getenv("GEMINI_API_KEY") else "demo-rules"}
 return await gemini_enhance(result,report)
