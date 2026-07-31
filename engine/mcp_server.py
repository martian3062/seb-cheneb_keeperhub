import json
import asyncio
from typing import Dict, Any, Optional
from mcp.server.fastmcp import FastMCP

from engine.models import Verdict
from engine.services.pipeline import decide_intent, get_or_create_agent
from engine.services.envelope import envelope_service
from engine.services.screen import screen_service
from engine.services.ledger import ledger_service
from engine.services.escalate import escalate_service, _ESCALATIONS
from engine.services.keeperhub import keeperhub_client

mcp = FastMCP("SEB-CHENEB Intent Firewall")

@mcp.tool()
async def propose_intent(
    agent_id: str,
    target: str,
    method: str,
    value_wei: int = 0,
    rationale: str = "Standard agent execution intent",
    calldata: str = "0x",
    chain: str = "ethereum",
    signature: str = "",
    nonce: int = 0,
    dial: int = 5
) -> str:
    """Proposes an execution intent to SEB-CHENEB firewall for evaluation and governing execution."""
    raw_intent = {
        "agent_id": agent_id,
        "agent_address": f"0x{hash(agent_id) & 0xffffffffffffffffffffffffffffffffffffffff:040x}",
        "target": target,
        "method": method,
        "value_wei": value_wei,
        "rationale": rationale,
        "calldata": calldata,
        "chain": chain,
        "signature": signature,
        "nonce": nonce,
        "dial": dial
    }

    decision = await decide_intent(raw_intent)
    result = {
        "intent_id": decision.intent_id,
        "verdict": decision.verdict.value,
        "reason": decision.reason,
        "clause": decision.clause,
        "tx_hash": decision.tx_hash,
        "escalation_id": decision.escalation_id,
        "anchored_tx": decision.anchored_tx,
        "decided_at": decision.decided_at
    }
    return json.dumps(result, indent=2)

@mcp.tool()
async def check_envelope(
    agent_id: str,
    target: str,
    method: str,
    value_wei: int = 0,
    dial: int = 5
) -> str:
    """Dry-run envelope check without side effects or audit records.

    Allows agent to check if proposed transaction fits envelope limits before committing.
    """
    env = envelope_service.derive(dial)
    spent_today = envelope_service.get_spent_today(agent_id)
    
    breach = None
    if not env.active:
        breach = "clause:envelope_inactive_observe_mode"
    elif value_wei > env.per_tx_cap_wei:
        breach = f"clause:per_tx_cap_exceeded ({value_wei} > {env.per_tx_cap_wei})"
    elif spent_today + value_wei > env.daily_cap_wei:
        breach = f"clause:daily_cap_exceeded ({spent_today + value_wei} > {env.daily_cap_wei})"

    res = {
        "allowed": breach is None,
        "breach_clause": breach,
        "per_tx_cap_wei": env.per_tx_cap_wei,
        "daily_cap_wei": env.daily_cap_wei,
        "remaining_daily_wei": max(0, env.daily_cap_wei - spent_today),
        "cooldown_sec": env.cooldown_sec,
        "requires_human_gate": value_wei > env.human_gate_above_wei,
        "requires_quorum": value_wei > env.quorum_above_wei
    }
    return json.dumps(res, indent=2)

@mcp.tool()
async def get_intent(intent_id: str) -> str:
    """Retrieves full decision record and KeeperHub execution status for a given intent ID."""
    decision = ledger_service.get_decision(intent_id)
    if not decision:
        return json.dumps({"error": f"Intent ID {intent_id} not found"}, indent=2)
    return json.dumps(decision.model_dump(), indent=2)

@mcp.tool()
async def list_decisions(
    agent_id: Optional[str] = None,
    verdict: Optional[str] = None,
    limit: int = 50
) -> str:
    """Lists recent policy decision records."""
    v_enum = Verdict(verdict) if verdict else None
    decisions = ledger_service.list_decisions(agent_id=agent_id, verdict=v_enum, limit=limit)
    return json.dumps([d.model_dump() for d in decisions], indent=2)

@mcp.tool()
async def respond_escalation(
    escalation_id: str,
    approver: str,
    approve: bool,
    note: Optional[str] = None
) -> str:
    """Resolves a pending high-stakes escalation (human gate or swarm quorum vote)."""
    esc = escalate_service.respond(escalation_id, approver, approve, note)
    if not esc:
        return json.dumps({"error": f"Escalation ID {escalation_id} not found or inactive"}, indent=2)

    # If approved, proceed with intent execution
    if esc.status == "APPROVED":
        decision = ledger_service.get_decision(esc.intent_id)
        if decision:
            decision.verdict = Verdict.ALLOW
            decision.reason = f"Escalation approved by {approver}"
            ledger_service.record(decision)

    return json.dumps(esc.model_dump(), indent=2)

@mcp.tool()
async def get_policy(agent_id: str, dial: int = 5) -> str:
    """Retrieves current risk dial policy envelope and remaining daily budget for an agent."""
    env = envelope_service.derive(dial)
    spent_today = envelope_service.get_spent_today(agent_id)
    policy_data = {
        "agent_id": agent_id,
        "dial": dial,
        "active": env.active,
        "per_tx_cap_wei": env.per_tx_cap_wei,
        "daily_cap_wei": env.daily_cap_wei,
        "spent_today_wei": spent_today,
        "remaining_daily_wei": max(0, env.daily_cap_wei - spent_today),
        "quorum_above_wei": env.quorum_above_wei,
        "human_gate_above_wei": env.human_gate_above_wei,
        "cooldown_sec": env.cooldown_sec
    }
    return json.dumps(policy_data, indent=2)

@mcp.resource("seb-cheneb://policy/{agent_id}")
async def policy_resource(agent_id: str) -> str:
    """Resource: returns current policy envelope limits for agent self-inspection."""
    return await get_policy(agent_id)

if __name__ == "__main__":
    mcp.run()
