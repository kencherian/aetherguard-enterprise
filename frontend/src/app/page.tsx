'use client';

import React, { useState } from 'react';

interface TriageResults {
  incident_detected: boolean;
  severity: string;
  reasoning: string;
  target_isolation_ip: string | null;
  recommended_vlsm_mask: string | null;
  bitwise_validation_passed: boolean;
  provenance_hash: string;
}

export default function ThreatCanvasDashboard() {
  const [sourceIp, setSourceIp] = useState('192.168.5.99');
  const [payloadText, setPayloadText] = useState('Alert: 45 failed root logging password attempts detected across a 3 second window interval.');
  const [processing, setProcessing] = useState(false);
  const [results, setResults] = useState<TriageResults | null>(null);

  const triggerSimulatedThreatLog = async () => {
    setProcessing(true);
    setResults(null);
    try {
      const response = await fetch('http://localhost:8000/api/v1/telemetry/ingest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          source_ip: sourceIp,
          destination_ip: "10.0.0.5",
          packet_size_bytes: 1420,
          protocol_type: "TCP",
          payload_summary: payloadText
        })
      });
      const data = await response.json();
      if (data.triage) {
        setResults(data.triage);
      }
    } catch (err) {
      console.error("Transmission error experienced", err);
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-slate-50 to-slate-400 bg-clip-text text-transparent">
          Autonomous Core Threat Canvas
        </h1>
        <p className="text-slate-400 text-sm mt-1">Simulate live network perimeter incidents and observe agent containment steps.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Control Interactive Parameters Card */}
        <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 space-y-4 shadow-xl backdrop-blur">
          <h2 className="text-lg font-bold border-b border-slate-800 pb-2 text-slate-100">Telemetry Simulation Node Injection</h2>
          <div>
            <label className="block text-xs font-mono uppercase tracking-wider text-slate-400 mb-2">Attacking Source IP Vector Address</label>
            <input 
              type="text" 
              className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-sm font-mono text-emerald-400 focus:outline-none focus:border-emerald-500 transition-all"
              value={sourceIp}
              onChange={(e) => setSourceIp(e.target.value)} 
            />
          </div>
          <div>
            <label className="block text-xs font-mono uppercase tracking-wider text-slate-400 mb-2">Telemetry Summary Payload Context</label>
            <textarea 
              rows={4}
              className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-emerald-500 transition-all resize-none"
              value={payloadText}
              onChange={(e) => setPayloadText(e.target.value)}
            />
          </div>
          <button
            onClick={triggerSimulatedThreatLog}
            disabled={processing}
            className="w-full py-2.5 bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-800 disabled:text-slate-500 font-medium text-sm transition-all rounded shadow-lg shadow-emerald-950/20 active:scale-[0.98]"
          >
            {processing ? 'Gemini Engine Evaluating...' : 'Inject Real-time Telemetry Data Packet'}
          </button>
        </div>

        {/* Live Visual Anomaly Display Console Output Card */}
        <div className="lg:col-span-2 bg-slate-900/60 border border-slate-800 rounded-xl p-6 flex flex-col justify-between shadow-xl backdrop-blur">
          <div>
            <h2 className="text-lg font-bold border-b border-slate-800 pb-2 mb-4 text-slate-100">Orchestrator Tracking Console Output</h2>
            
            {!results && !processing && (
              <div className="text-center py-16 text-slate-500 border border-dashed border-slate-800 rounded-lg font-mono text-sm px-4">
                No active threats detected. System status operational. Ingest packet data streams to initialize triage.
              </div>
            )}

            {processing && (
              <div className="space-y-4 animate-pulse py-4">
                <div className="h-4 bg-slate-800 rounded w-1/4" />
                <div className="h-16 bg-slate-800 rounded" />
                <div className="h-10 bg-slate-800 rounded w-3/4" />
              </div>
            )}

            {results && (
              <div className="space-y-6 text-sm animate-fade-in">
                <div className="flex justify-between items-center p-3 bg-slate-950 border border-slate-800 rounded-lg">
                  <span className="font-mono text-xs text-slate-400">ANOMALY DETECTED FLAG STATUS:</span>
                  <span className={`px-3 py-0.5 rounded text-xs font-bold font-mono tracking-wide ${results.incident_detected ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'}`}>
                    {results.incident_detected ? 'ALERT: BREACH ACTIVE' : 'SECURE'}
                  </span>
                </div>

                <div>
                  <h3 className="text-slate-400 font-mono text-xs uppercase mb-1.5 tracking-wider">Agent Reasoning Strategy Track:</h3>
                  <p className="bg-slate-950 p-3 rounded border border-slate-800 text-slate-200 font-sans leading-relaxed shadow-inner">{results.reasoning}</p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="bg-slate-950 p-3 rounded border border-slate-800">
                    <span className="text-xs font-mono text-slate-400 block mb-1 tracking-wider">ISOLATION PARAMETERS:</span>
                    <span className="font-mono text-amber-400 font-bold text-base">{results.target_isolation_ip ? `${results.target_isolation_ip}/${results.recommended_vlsm_mask}` : 'NONE REQUIRED'}</span>
                  </div>
                  <div className="bg-slate-950 p-3 rounded border border-slate-800">
                    <span className="text-xs font-mono text-slate-400 block mb-1 tracking-wider">BITWISE SYSTEM INTERLOCK:</span>
                    <span className={`font-mono font-bold text-base ${results.bitwise_validation_passed ? 'text-emerald-400' : 'text-rose-400'}`}>
                      {results.bitwise_validation_passed ? 'PASSED: RULE INSTALLED' : 'FAIL: OVERRIDE INJECTED'}
                    </span>
                  </div>
                </div>

                <div>
                  <span className="text-xs font-mono text-slate-400 block mb-1 tracking-wider">CRYPTOGRAPHIC PROVENANCE TRACE (SHA-256):</span>
                  <span className="font-mono text-[11px] text-slate-500 block break-all select-all bg-slate-950 p-2.5 rounded border border-slate-800/60 font-medium">{results.provenance_hash}</span>
                </div>
              </div>
            )}
          </div>
          
          {results && (
            <div className="mt-6 pt-4 border-t border-slate-800/80 flex justify-between items-center text-xs font-mono text-slate-500">
              <span>Agent Status: Evaluation Complete</span>
              <span>Framework: DORA/ISO27001 Validated</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}