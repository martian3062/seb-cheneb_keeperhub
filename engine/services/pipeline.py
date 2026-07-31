import time
import uuid
from typing import Dict, Any, Tuple
from engine.models import Intent, Decision, Verdict, Agent
from engine.services.admit import admit_service
from engine.services.envelope import envelope_service
from engine.services.screen import screen_service
from engine.services.escalate import escalate_service
from engine.services.ledger import ledger_service
from engine.services.keeperhub import keeperhub_client
from engine.services.anchor import anchor_service

_AGENTS: Dict[str, Agent] = {}

def get_or_create_agent(agent_id: str, agent_address: str, dial: int = 5) -> Agent:
    if agent_id not in _AGENTS:
        _AGENTS[agent_id] = Agent(
            id=agent_id,
            address=agent_address,
            name=f"Agent-{agent_id}",
            dial=dial,
            pubkey="",
            baseline_max_value_wei=100 * 10**18,
            active=True
        )
    return _AGENTS[agent_id]

def update_agent_dial(agent_id: str, dial: int) -> Agent:
    agent = _AGENTS.get(agent_id)
    if not agent:
        agent = get_or_create_agent(agent_id, f"0x{agent_id[:40]}", dial)
    agent.dial = dial
    return agent

async def decide_intent(raw_intent: Dict[str, Any]) -> Decision:
    """Core decision pipeline:

    1 ADMIT -> 2 ENVELOPE -> 3 SCREEN -> 4 ESCALATE -> 5 RECORD -> ANCHOR -> EXECUTE
    Order invariant: RECORD -> ANCHOR -> EXECUTE.
    """
    agent_id = raw_intent.get("agent_id", "default_agent")
    agent_address = raw_intent.get("agent_address", "0x1111111111111111111111111111111111111111")
    dial = raw_intent.get("dial", 5)

    agent = get_or_create_agent(agent_id, agent_address, dial)

    intent = Intent(
        id=raw_intent.get("id") or f"int_{uuid.uuid4().hex[:12]}",
        agent_id=agent.id,
        agent_address=agent.address,
        chain=raw_intent.get("chain", "ethereum"),
        target=raw_intent.get("target", "0x0000000000000000000000000000000000000000"),
        method=raw_intent.get("method", "transfer(address,uint256)"),
        calldata=raw_intent.get("calldata", "0x"),
        value_wei=raw_intent.get("value_wei", 0),
        rationale=raw_intent.get("rationale", "Standard execution request"),
        nonce=raw_intent.get("nonce", int(time.time())),
        signature=raw_intent.get("signature", ""),
        sponsored=raw_intent.get("sponsored", True)
    )

    # 1. Stage 1 ADMIT — HMAC signature & replay guard
    if intent.signature and not admit_service.verify(raw_intent, agent):
        d = Decision(
            intent_id=intent.id,
            agent_id=agent.id,
            verdict=Verdict.DENY,
            reason="stage_1_admit_failed: invalid HMAC signature or replayed nonce",
            clause="clause:admit_identity_rejected"
        )
        return ledger_service.record(d)

    # 2. Stage 2 ENVELOPE — Deterministic limits
    env = envelope_service.derive(agent.dial)
    spent_today = envelope_service.get_spent_today(agent.id)
    envelope_breach = envelope_service.check(intent, env, spent_today)
    if envelope_breach:
        d = Decision(
            intent_id=intent.id,
            agent_id=agent.id,
            verdict=Verdict.DENY,
            reason=f"stage_2_envelope_breach: {envelope_breach}",
            clause=envelope_breach
        )
        return ledger_service.record(d)

    # 3. Stage 3 SCREEN — Simulation & rationale injection sentinel
    sim = screen_service.simulate(intent)
    if not sim.ok:
        d = Decision(
            intent_id=intent.id,
            agent_id=agent.id,
            verdict=Verdict.DENY,
            reason=f"stage_3_simulation_failed: {sim.reason}",
            clause=f"clause:simulation_rejection ({sim.reason})"
        )
        return ledger_service.record(d)

    risk = screen_service.assess_risk(intent, sim, agent)
    if screen_service.injection_suspected(intent.rationale):
        esc = escalate_service.create_human_gate(intent, ttl_sec=600)
        d = Decision(
            intent_id=intent.id,
            agent_id=agent.id,
            verdict=Verdict.ESCALATE,
            reason="stage_3_screen_alert: prompt injection pattern detected in rationale",
            clause="clause:rationale_injection_suspect",
            risk_score=risk.score,
            risk_details={"flags": risk.flags},
            escalation_id=esc.id
        )
        return ledger_service.record(d)

    # 4. Stage 4 ESCALATE — High value or anomalous risk
    if intent.value_wei > env.human_gate_above_wei:
        esc = escalate_service.create_human_gate(intent, ttl_sec=600)
        d = Decision(
            intent_id=intent.id,
            agent_id=agent.id,
            verdict=Verdict.ESCALATE,
            reason=f"stage_4_escalate_human: value {intent.value_wei} exceeds human gate threshold {env.human_gate_above_wei}",
            clause="clause:human_gate_threshold_exceeded",
            risk_score=risk.score,
            risk_details={"flags": risk.flags},
            escalation_id=esc.id
        )
        return ledger_service.record(d)

    if intent.value_wei > env.quorum_above_wei or risk.anomalous:
        esc = escalate_service.create_swarm_quorum(intent, n=2, m=3, ttl_sec=300)
        d = Decision(
            intent_id=intent.id,
            agent_id=agent.id,
            verdict=Verdict.ESCALATE,
            reason=f"stage_4_escalate_quorum: value {intent.value_wei} requires 2-of-3 swarm consensus quorum",
            clause="clause:swarm_quorum_required",
            risk_score=risk.score,
            risk_details={"flags": risk.flags},
            escalation_id=esc.id
        )
        return ledger_service.record(d)

    # 5. Stage 5 RECORD -> ANCHOR -> EXECUTE
    d = Decision(
        intent_id=intent.id,
        agent_id=agent.id,
        verdict=Verdict.ALLOW,
        reason="intent_approved_all_stages_passed",
        clause="clause:policy_envelope_cleared",
        risk_score=risk.score,
        risk_details={"flags": risk.flags}
    )

    # Record signed decision first
    recorded_decision = ledger_service.record(d)
    envelope_service.record_spend(agent.id, intent.value_wei)

    # Anchor onchain in PolicyRegistry.sol
    tx_anchor = await anchor_service.write_anchor(agent.address, intent.id, 0, intent.value_wei)
    recorded_decision.anchored_tx = tx_anchor

    # Execute via KeeperHub
    execution = await keeperhub_client.execute(intent)
    recorded_decision.execution_ref = execution.keeperhub_ref
    recorded_decision.tx_hash = execution.tx_hash

    return recorded_decision
