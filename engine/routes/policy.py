from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any
from engine.services.envelope import envelope_service
from engine.services.pipeline import update_agent_dial, get_or_create_agent

router = APIRouter(prefix="/api/policy", tags=["Policy"])

@router.get("/{agent_id}")
async def get_policy_envelope(agent_id: str, dial: int = 5):
    """Retrieves policy envelope parameters and remaining budget for an agent."""
    env = envelope_service.derive(dial)
    spent_today = envelope_service.get_spent_today(agent_id)
    return {
        "agent_id": agent_id,
        "dial": dial,
        "active": env.active,
        "per_tx_cap_wei": env.per_tx_cap_wei,
        "daily_cap_wei": env.daily_cap_wei,
        "spent_today_wei": spent_today,
        "remaining_daily_wei": max(0, env.daily_cap_wei - spent_today),
        "quorum_above_wei": env.quorum_above_wei,
        "human_gate_above_wei": env.human_gate_above_wei,
        "cooldown_sec": env.cooldown_sec,
        "drawdown_bps": env.drawdown_bps
    }

@router.post("/dial")
async def update_risk_dial(payload: Dict[str, Any] = Body(...)):
    """Updates Risk Dial (1..10) for an agent."""
    agent_id = payload.get("agent_id", "default_agent")
    dial = payload.get("dial", 5)

    if dial < 1 or dial > 10:
        raise HTTPException(status_code=400, detail="Dial must be between 1 and 10")

    agent = update_agent_dial(agent_id, dial)
    env = envelope_service.derive(dial)
    return {
        "success": True,
        "agent": agent.model_dump(),
        "envelope": env.model_dump()
    }
