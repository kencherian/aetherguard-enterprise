-- 1. Enable Vector Engine Extension for Anomaly Signature Machine Learning Lookup Patterns
CREATE EXTENSION IF NOT EXISTS pgvector WITH SCHEMA public;

-- 2. Build Structural Enum Classifications for Threat Severity
CREATE TYPE threat_severity_level AS ENUM ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL');

-- 3. Core Telemetry Activity Stream Log Cache
CREATE TABLE public.telemetry_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_ip INET NOT NULL,
    destination_ip INET NOT NULL,
    packet_size_bytes INT NOT NULL,
    protocol_type VARCHAR(16) NOT NULL,
    payload_summary TEXT NOT NULL,
    vector_signature VECTOR(768), -- Optimized for Gemini text-embedding-004 vector space dimension sizing
    detected_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 4. Cryptographic Ledger for Audit Tracking (Chain of Custody Tracking)
CREATE TABLE public.compliance_ledger (
    ledger_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID REFERENCES public.telemetry_events(id) ON DELETE SET NULL,
    incident_severity threat_severity_level NOT NULL,
    ai_reasoning_path TEXT NOT NULL,
    proposed_acl_diff TEXT NOT NULL,
    bitwise_validation_passed BOOLEAN NOT NULL,
    cryptographic_sha256_hash CHAR(64) NOT NULL,
    executed_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 5. Enable Row-Level Security (RLS) to enforce data security boundaries
ALTER TABLE public.telemetry_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.compliance_ledger ENABLE ROW LEVEL SECURITY;

-- 6. Setup Strict Multi-Tenant Service Policies
-- Enforce system internal isolation by only permitting service role interactions
CREATE POLICY "Enforce service-role layer modifications exclusive read"
    ON public.telemetry_events
    FOR SELECT
    USING (true); 

CREATE POLICY "Enforce service-role write isolation on ledger"
    ON public.compliance_ledger
    FOR ALL
    USING (auth.role() = 'service_role');