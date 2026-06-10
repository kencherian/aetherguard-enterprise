import json
import hashlib
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import Optional
from app.config import settings
from app.utils.bitwise_validator import BitwiseValidator

# 1. Define the exact JSON schema structure we want Gemini to guarantee
class ThreatTriageSchema(BaseModel):
    incident_detected: bool = Field(description="Set to true if the telemetry analysis shows an active attack or unauthorized exploit.")
    severity: str = Field(description="Must be strictly one of: LOW, MEDIUM, HIGH, CRITICAL")
    reasoning: str = Field(description="Clear technical justification tracking the operational anomaly.")
    target_isolation_ip: Optional[str] = Field(None, description="The specific rogue source IP address that needs containment, if any.")
    recommended_vlsm_mask: Optional[str] = Field("32", description="The recommended VLSM prefix length for containment (typically 32 to isolate a single host).")

class AIAgentOrchestrator:
    def __init__(self):
        # Initialize the modern Gemini client using our configuration variable
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        # We target gemini-2.5-flash as it is highly optimized for fast, real-time structured reasoning tasks
        self.model_name = "gemini-2.5-flash"

    def analyze_and_triage_anomaly(self, telemetry_payload: dict) -> dict:
        """
        Ingests unstructured network logs, analyzes them via Gemini using strict structured parameters,
        and runs the result through our bitwise safety interlocks.
        """
        prompt = f"""
        You are the AetherGuard Manager Agent, an elite automated incident response core. 
        Analyze the following real-time telemetry log event metadata for indicators of compromise (IoC), 
        credential stuffing, lateral movement, or unauthorized asset discovery:
        
        {json.dumps(telemetry_payload)}
        
        Evaluate the context and populate the requested structural schema fields completely.
        """

        try:
            # Call Gemini with native structured schema constraints
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ThreatTriageSchema,
                    temperature=0.1, # Keep it highly deterministic
                ),
            )
            
            response_text = response.text
            if not response_text:
                raise ValueError("The Gemini API engine returned an empty or void structural response content.")


            # The text parameter is guaranteed to be clean valid JSON matching our Pydantic model
            triage_data = json.loads(response_text)
            
        except Exception as e:
            # Fault-tolerant fallback if the network or provider is completely unreachable
            return {
                "incident_detected": False,
                "severity": "LOW",
                "reasoning": f"System engine routing exception fallback triggered: {str(e)}",
                "target_isolation_ip": None,
                "recommended_vlsm_mask": "32",
                "bitwise_validation_passed": True,
                "provenance_hash": hashlib.sha256(b"fallback").hexdigest()
            }

        # 2. Extract containment fields and tie into our deterministic safety layer
        if triage_data.get("incident_detected") and triage_data.get("target_isolation_ip"):
            ip = triage_data["target_isolation_ip"]
            mask = triage_data.get("recommended_vlsm_mask") or "32"
            
            # Pass rule through our hard-coded math boundaries
            is_safe = BitwiseValidator.validate_quarantine_subnet(ip, mask)
            triage_data["bitwise_validation_passed"] = is_safe
            
            if not is_safe:
                triage_data["reasoning"] += " [SAFETY INTERLOCK TRIGGERED: AUTOMATED ACTION ABORTED. PROPOSED INTERVENTION ATTEMPTED TO ISOLATE A PROTECTED SYSTEM CORE NETWORK AREA]"
        else:
            triage_data["bitwise_validation_passed"] = True

        # 3. Compute structural verification hash for immutable logging chain-of-custody
        hash_source = f"{json.dumps(triage_data)}-{triage_data['bitwise_validation_passed']}"
        triage_data["provenance_hash"] = hashlib.sha256(hash_source.encode('utf-8')).hexdigest()
        
        return triage_data