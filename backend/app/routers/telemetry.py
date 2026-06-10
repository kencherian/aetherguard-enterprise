from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from app.database import supabase_client
from app.utils.ai_orchestration import AIAgentOrchestrator
from typing import Any

# Initialize the router with clean structural tagging wrappers
router = APIRouter(prefix="/api/v1/telemetry", tags=["Telemetry Edge Pipeline"])
orchestrator = AIAgentOrchestrator()

# Define the incoming data wire contract via Pydantic v2 Specifications
class TelemetryIngestSchema(BaseModel):
    source_ip: str = Field(..., json_schema_extra={"example": "192.168.1.45"})
    destination_ip: str = Field(..., json_schema_extra={"example": "10.0.0.5"})
    packet_size_bytes: int = Field(..., gt=0)
    protocol_type: str = Field(..., json_schema_extra={"example": "TCP"})
    payload_summary: str = Field(..., json_schema_extra={"example": "Repeated unauthorized RPC binding requests across administration ports."})

@router.post("/ingest", status_code=status.HTTP_201_CREATED)
async def ingest_network_telemetry(payload: TelemetryIngestSchema):
    try:
        # 1. Store incoming metadata packet logs inside the Supabase telemetry_events table
        db_record = {
            "source_ip": payload.source_ip,
            "destination_ip": payload.destination_ip,
            "packet_size_bytes": payload.packet_size_bytes,
            "protocol_type": payload.protocol_type,
            "payload_summary": payload.payload_summary
        }
        
        inserted_telemetry = supabase_client.table("telemetry_events").insert(db_record).execute()
        
        # Pull out data and run an explicit type-guard check to satisfy Pylance static analysis
        response_data = inserted_telemetry.data
        if not response_data or len(response_data) == 0:
            raise HTTPException(status_code=500, detail="Database write sequence rejected entry parameters.")
        
        # Cast the first record clearly as a standard dictionary to resolve the index/subscript warnings
        first_record: Any = response_data[0]
        event_id = first_record["id"]
        
        # 2. Feed the log event parameters into the Gemini Agentic Orchestrator
        ai_triage = orchestrator.analyze_and_triage_anomaly(db_record)
        
        # 3. Format isolation diff profile based on agent responses
        proposed_diff = "NONE"
        if ai_triage.get("incident_detected") and ai_triage.get("bitwise_validation_passed"):
            ip = ai_triage.get("target_isolation_ip")
            mask = ai_triage.get("recommended_vlsm_mask", "32")
            proposed_diff = f"DENY SRC {ip}/{mask}"
        
        # 4. Construct an immutable record block inside our compliance_ledger table
        ledger_record = {
            "event_id": event_id,
            "incident_severity": ai_triage.get("severity", "LOW") if ai_triage.get("incident_detected") else "LOW",
            "ai_reasoning_path": ai_triage.get("reasoning", "Metrics within target base bounds."),
            "proposed_acl_diff": proposed_diff,
            "bitwise_validation_passed": ai_triage.get("bitwise_validation_passed", True),
            "cryptographic_sha256_hash": ai_triage.get("provenance_hash")
        }
        
        supabase_client.table("compliance_ledger").insert(ledger_record).execute()
        
        return {
            "status": "PROCESSED",
            "event_id": event_id,
            "triage": ai_triage,
            "ledger_action_applied": proposed_diff
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline Processing Fault Exception: {str(e)}")