import json, logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from app.db import init_db, rows, decide_approval, audit
from app.schemas import ApprovalDecision
from app.consumer import KafkaWorker
from app.sentinel import add_incident_comment

logging.basicConfig(level=logging.INFO)
worker = KafkaWorker()

@asynccontextmanager
async def lifespan(app):
    init_db(); worker.start()
    yield
    worker.stop()

app = FastAPI(title="Brute Force SIEM AI MVP", version="0.1.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status":"ok","input_topic":"edr_threats"}

@app.get("/api/v1/investigations")
def investigations():
    return rows("SELECT * FROM investigations ORDER BY created_at DESC LIMIT 200")

@app.get("/api/v1/investigations/{incident_id}")
def investigation(incident_id):
    found = rows("SELECT * FROM investigations WHERE incident_id=?", (incident_id,))
    if not found: raise HTTPException(404, "Investigation not found")
    item = found[0]; item["result"] = json.loads(item.pop("result_json")); return item

@app.get("/api/v1/approvals")
def approvals():
    result = rows("SELECT * FROM approvals ORDER BY created_at DESC LIMIT 200")
    for item in result:
        item["proposal"] = json.loads(item.pop("proposal_json"))
        decision = item.pop("decision_json")
        if decision: item["decision"] = json.loads(decision)
    return result

@app.post("/api/v1/approvals/{approval_id}/decision")
def decide(approval_id, body: ApprovalDecision):
    decision = body.model_dump()
    if not decide_approval(approval_id, decision):
        raise HTTPException(404, "Approval not found or already decided")
    found = rows("SELECT incident_id FROM approvals WHERE approval_id=?", (approval_id,))
    incident_id = found[0]["incident_id"]
    audit(incident_id, "analyst_decision", {"approval_id":approval_id, **decision})
    comment = f"AI investigation reviewed by {body.reviewer}. Decision: {body.decision}. {body.comment}"
    sentinel_result = add_incident_comment(incident_id, comment)
    return {"approval_id":approval_id,"status":body.decision,"sentinel_update":sentinel_result,
            "message":"Decision recorded. No infrastructure remediation is executed."}

@app.post("/api/v1/knowledge/ingest")
def knowledge_ingest():
    from app.rag.ingest import main as ingest
    try: ingest(); return {"status":"completed"}
    except Exception as exc: raise HTTPException(500, f"Knowledge ingestion failed: {type(exc).__name__}")
