'use client';

import React, { useState, useEffect } from 'react';
import { 
  ShieldCheck, 
  ShieldAlert, 
  ShieldX, 
  Activity, 
  Sliders, 
  CheckCircle2, 
  XCircle, 
  AlertTriangle, 
  Zap, 
  RefreshCw, 
  Lock, 
  Terminal,
  Cpu
} from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

export default function ConsoleDashboard() {
  const [decisions, setDecisions] = useState<any[]>([]);
  const [pendingEscalations, setPendingEscalations] = useState<any[]>([]);
  const [alarmActive, setAlarmActive] = useState<bool>(false);
  const [reconcileReport, setReconcileReport] = useState<any>(null);
  const [dial, setDial] = useState<number>(5);
  const [agentId, setAgentId] = useState<string>('demo_agent_01');
  const [envelopeInfo, setEnvelopeInfo] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<'feed' | 'graph' | 'escalations' | 'reconcile' | 'policy'>('feed');

  // Fetch initial policy envelope
  const fetchPolicy = async (d: number) => {
    try {
      const res = await fetch(`${API_BASE}/policy/${agentId}?dial=${d}`);
      if (res.ok) {
        const data = await res.json();
        setEnvelopeInfo(data);
      }
    } catch (e) {
      console.error('Failed to fetch policy:', e);
    }
  };

  // Fetch pending escalations
  const fetchEscalations = async () => {
    try {
      const res = await fetch(`${API_BASE}/escalations/pending`);
      if (res.ok) {
        const data = await res.json();
        setPendingEscalations(data.escalations || []);
      }
    } catch (e) {
      console.error('Failed to fetch escalations:', e);
    }
  };

  // Update dial
  const handleDialChange = async (newDial: number) => {
    setDial(newDial);
    fetchPolicy(newDial);
    try {
      await fetch(`${API_BASE}/policy/dial`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ agent_id: agentId, dial: newDial }),
      });
    } catch (e) {
      console.error('Failed to update dial:', e);
    }
  };

  // Resolve escalation
  const handleRespondEscalation = async (escalationId: string, approve: boolean) => {
    try {
      await fetch(`${API_BASE}/escalations/respond`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          escalation_id: escalationId,
          approver: 'operator_human',
          approve: approve,
          note: approve ? 'Approved via Console UI' : 'Rejected by human operator',
        }),
      });
      fetchEscalations();
    } catch (e) {
      console.error('Failed to resolve escalation:', e);
    }
  };

  // Inject orphan for demo
  const handleInjectOrphan = async () => {
    try {
      const res = await fetch(`${API_BASE}/reconcile/inject-orphan`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          target: '0x9999999999999999999999999999999999999999',
          value_wei: '5000000000000000000',
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setAlarmActive(true);
        setReconcileReport(data.reconcile_report);
      }
    } catch (e) {
      console.error('Failed to inject orphan:', e);
    }
  };

  // SSE Stream Effect
  useEffect(() => {
    fetchPolicy(dial);
    fetchEscalations();

    const eventSource = new EventSource(`${API_BASE}/stream`);
    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.decisions) setDecisions(data.decisions);
        if (data.alarm_active !== undefined) setAlarmActive(data.alarm_active);
        if (data.reconcile_report) setReconcileReport(data.reconcile_report);
      } catch (err) {
        console.error('SSE Error:', err);
      }
    };

    return () => {
      eventSource.close();
    };
  }, []);

  return (
    <div className="min-h-screen flex flex-col bg-[#0b0f17]">
      {/* Header Banner */}
      <header className="border-b border-gray-800 bg-[#0d131f]/80 backdrop-blur-md sticky top-0 z-50 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center space-[#0d131f]">
          <div className="bg-blue-600/20 p-2.5 rounded-xl border border-blue-500/30 mr-3">
            <ShieldCheck className="w-6 h-6 text-blue-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
              SEB-CHENEB
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-500/10 text-blue-400 border border-blue-500/20">
                Intent Firewall
              </span>
            </h1>
            <p className="text-xs text-gray-400">
              The governor between agent reasoning and KeeperHub onchain execution
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2 bg-gray-900/60 border border-gray-800 rounded-lg px-3 py-1.5 text-xs text-gray-300">
            <Activity className="w-3.5 h-3.5 text-emerald-400 animate-pulse" />
            <span>KeeperHub Engine: Active</span>
          </div>

          <button
            onClick={handleInjectOrphan}
            className="flex items-center space-x-1.5 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30 px-3 py-1.5 rounded-lg text-xs font-medium transition"
          >
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Force Orphan Alarm</span>
          </button>
        </div>
      </header>

      {/* Alarm Warning Banner */}
      {alarmActive && (
        <div className="bg-rose-950/80 border-b border-rose-600/50 px-6 py-3 text-rose-200 flex items-center justify-between glow-red">
          <div className="flex items-center space-x-3">
            <ShieldAlert className="w-5 h-5 text-rose-400 animate-bounce" />
            <div>
              <span className="font-bold">RECONCILIATION ALARM ACTIVE:</span>
              <span className="ml-2 text-sm text-rose-300">
                Executed transaction detected on KeeperHub without matching signed ALLOW! Agent execution halted.
              </span>
            </div>
          </div>
          <span className="text-xs bg-rose-900/80 px-2.5 py-1 rounded text-rose-300 border border-rose-700/50">
            Orphans: {reconcileReport?.orphan_count || 1}
          </span>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 p-6 max-w-7xl mx-auto w-full grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Left Sidebar Control Dial Panel */}
        <div className="lg:col-span-1 space-y-6">
          <div className="glass-panel p-5 rounded-2xl border border-gray-800 space-y-5">
            <div className="flex items-center justify-between border-b border-gray-800 pb-3">
              <h2 className="text-sm font-semibold text-gray-200 flex items-center gap-2">
                <Sliders className="w-4 h-4 text-blue-400" />
                Risk Dial Governor
              </h2>
              <span className="text-xs font-mono font-bold bg-blue-500/20 text-blue-400 px-2.5 py-1 rounded-md border border-blue-500/30">
                Dial {dial} / 10
              </span>
            </div>

            {/* Slider */}
            <div className="space-y-3">
              <input
                type="range"
                min="1"
                max="10"
                value={dial}
                onChange={(e) => handleDialChange(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-800 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
              <div className="flex justify-between text-[10px] text-gray-500 font-mono">
                <span>1 (Observe)</span>
                <span>5 (Balanced)</span>
                <span>10 (Autonomous)</span>
              </div>
            </div>

            {/* Envelope Specs */}
            {envelopeInfo && (
              <div className="space-y-2.5 text-xs font-mono bg-gray-950/60 p-3.5 rounded-xl border border-gray-800/80">
                <div className="flex justify-between text-gray-400">
                  <span>Status:</span>
                  <span className={envelopeInfo.active ? 'text-emerald-400' : 'text-amber-400'}>
                    {envelopeInfo.active ? 'Active (Screen & Commit)' : 'Observe Only'}
                  </span>
                </div>
                <div className="flex justify-between text-gray-400">
                  <span>Per-Tx Cap:</span>
                  <span className="text-gray-200 font-semibold">
                    {(envelopeInfo.per_tx_cap_wei / 1e18).toFixed(1)} ETH
                  </span>
                </div>
                <div className="flex justify-between text-gray-400">
                  <span>Daily Cap:</span>
                  <span className="text-gray-200 font-semibold">
                    {(envelopeInfo.daily_cap_wei / 1e18).toFixed(1)} ETH
                  </span>
                </div>
                <div className="flex justify-between text-gray-400">
                  <span>Quorum Above:</span>
                  <span className="text-blue-400">
                    {(envelopeInfo.quorum_above_wei / 1e18).toFixed(1)} ETH
                  </span>
                </div>
                <div className="flex justify-between text-gray-400">
                  <span>Human Gate Above:</span>
                  <span className="text-amber-400">
                    {(envelopeInfo.human_gate_above_wei / 1e18).toFixed(1)} ETH
                  </span>
                </div>
                <div className="flex justify-between text-gray-400">
                  <span>Cooldown:</span>
                  <span className="text-gray-300">{envelopeInfo.cooldown_sec}s</span>
                </div>
              </div>
            )}
          </div>

          {/* Quick Metrics */}
          <div className="glass-panel p-4 rounded-2xl border border-gray-800 grid grid-cols-2 gap-3 text-center">
            <div className="bg-gray-900/40 p-3 rounded-xl border border-gray-800">
              <span className="text-[10px] text-gray-400 uppercase tracking-wider block">Decisions</span>
              <span className="text-lg font-bold text-white font-mono">{decisions.length}</span>
            </div>
            <div className="bg-gray-900/40 p-3 rounded-xl border border-gray-800">
              <span className="text-[10px] text-gray-400 uppercase tracking-wider block">Pending Gates</span>
              <span className="text-lg font-bold text-amber-400 font-mono">{pendingEscalations.length}</span>
            </div>
          </div>
        </div>

        {/* Right Main Content Panel */}
        <div className="lg:col-span-3 space-y-6">
          {/* Navigation Tabs */}
          <div className="flex border-b border-gray-800 space-x-6 text-sm font-medium text-gray-400">
            <button
              onClick={() => setActiveTab('feed')}
              className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
                activeTab === 'feed'
                  ? 'border-blue-500 text-blue-400 font-semibold'
                  : 'border-transparent hover:text-gray-200'
              }`}
            >
              <Activity className="w-4 h-4" />
              <span>Live Decision Feed</span>
            </button>

            <button
              onClick={() => setActiveTab('escalations')}
              className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
                activeTab === 'escalations'
                  ? 'border-blue-500 text-blue-400 font-semibold'
                  : 'border-transparent hover:text-gray-200'
              }`}
            >
              <Lock className="w-4 h-4" />
              <span>Pending Escalations ({pendingEscalations.length})</span>
            </button>

            <button
              onClick={() => setActiveTab('reconcile')}
              className={`pb-3 flex items-center space-x-2 border-b-2 transition ${
                activeTab === 'reconcile'
                  ? 'border-blue-500 text-blue-400 font-semibold'
                  : 'border-transparent hover:text-gray-200'
              }`}
            >
              <RefreshCw className="w-4 h-4" />
              <span>Reconciliation Audit</span>
            </button>
          </div>

          {/* TAB 1: Live Feed */}
          {activeTab === 'feed' && (
            <div className="space-y-4">
              {decisions.length === 0 ? (
                <div className="glass-panel p-8 text-center text-gray-500 rounded-2xl border border-gray-800">
                  <Activity className="w-8 h-8 text-gray-600 mx-auto mb-2 animate-pulse" />
                  <p className="text-sm">Awaiting incoming intent evaluations...</p>
                </div>
              ) : (
                decisions.map((item) => (
                  <div
                    key={item.intent_id}
                    className="glass-panel p-4 rounded-xl border border-gray-800/80 hover:border-gray-700 transition flex items-start justify-between"
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-center space-x-2.5">
                        <span
                          className={`px-2.5 py-0.5 rounded-md text-xs font-mono font-bold border ${
                            item.verdict === 'ALLOW'
                              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                              : item.verdict === 'DENY'
                              ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                              : 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                          }`}
                        >
                          {item.verdict}
                        </span>
                        <span className="text-xs font-mono text-gray-400">{item.intent_id}</span>
                      </div>
                      <p className="text-xs text-gray-300 font-mono">{item.reason}</p>
                      {item.tx_hash && (
                        <p className="text-[11px] text-blue-400/80 font-mono truncate max-w-lg">
                          Tx: {item.tx_hash}
                        </p>
                      )}
                    </div>

                    <div className="text-right text-[11px] text-gray-500 font-mono">
                      {new Date(item.decided_at * 1000).toLocaleTimeString()}
                    </div>
                  </div>
                ))
              )}
            </div>
          )}

          {/* TAB 2: Escalations */}
          {activeTab === 'escalations' && (
            <div className="space-y-4">
              {pendingEscalations.length === 0 ? (
                <div className="glass-panel p-8 text-center text-gray-500 rounded-2xl border border-gray-800">
                  <CheckCircle2 className="w-8 h-8 text-emerald-500/50 mx-auto mb-2" />
                  <p className="text-sm">No pending escalations awaiting operator review.</p>
                </div>
              ) : (
                pendingEscalations.map((esc) => (
                  <div
                    key={esc.id}
                    className="glass-panel p-5 rounded-2xl border border-amber-500/30 bg-amber-500/5 space-y-3"
                  >
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-mono text-amber-400 font-semibold bg-amber-500/20 px-2.5 py-1 rounded border border-amber-500/30">
                        {esc.kind} Escalation
                      </span>
                      <span className="text-xs text-gray-400 font-mono">ID: {esc.id}</span>
                    </div>

                    <p className="text-xs text-gray-300 font-mono">{esc.resolution_note}</p>

                    <div className="flex items-center justify-end space-x-3 pt-2">
                      <button
                        onClick={() => handleRespondEscalation(esc.id, false)}
                        className="px-4 py-1.5 rounded-lg text-xs bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30 transition"
                      >
                        Reject Intent
                      </button>
                      <button
                        onClick={() => handleRespondEscalation(esc.id, true)}
                        className="px-4 py-1.5 rounded-lg text-xs bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 font-semibold transition"
                      >
                        Approve & Execute
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          )}

          {/* TAB 3: Reconciliation */}
          {activeTab === 'reconcile' && (
            <div className="space-y-4">
              <div className="glass-panel p-6 rounded-2xl border border-gray-800 space-y-4">
                <h3 className="text-sm font-semibold text-gray-200 flex items-center gap-2">
                  <RefreshCw className="w-4 h-4 text-blue-400" />
                  KeeperHub ↔ SEB-CHENEB Audit Reconciliation
                </h3>

                <div className="grid grid-cols-3 gap-4 text-center">
                  <div className="bg-emerald-500/10 border border-emerald-500/20 p-4 rounded-xl">
                    <span className="text-xs text-emerald-400 block">Matched Executions</span>
                    <span className="text-2xl font-bold text-emerald-300 font-mono">
                      {reconcileReport?.matched_count || 0}
                    </span>
                  </div>
                  <div className="bg-rose-500/10 border border-rose-500/20 p-4 rounded-xl">
                    <span className="text-xs text-rose-400 block">Orphan Executions (Alarms)</span>
                    <span className="text-2xl font-bold text-rose-300 font-mono">
                      {reconcileReport?.orphan_count || 0}
                    </span>
                  </div>
                  <div className="bg-gray-800/40 border border-gray-700/50 p-4 rounded-xl">
                    <span className="text-xs text-gray-400 block">Unexecuted Ghosts</span>
                    <span className="text-2xl font-bold text-gray-300 font-mono">
                      {reconcileReport?.ghost_count || 0}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
