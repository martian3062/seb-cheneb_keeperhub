from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any
from engine.services.pipeline import decide_intent
from engine.services.envelope import envelope_service

router = APIRouter(prefix="/api/intents", tags=["Intents"])

@router.post("/propose")
async def propose_intent_endpoint(raw_intent: Dict[str, Any] = Body(...)):
    """API endpoint to propose an intent for firewall policy evaluation and execution."""
    try:
        decision = await decide_intent(raw_intent)
        return {
            "success": True,
            "decision": decision.model_dump()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/check")
async def check_envelope_endpoint(payload: Dict[str, Any] = Body(...)):
    """Dry-run check if an intent satisfies the policy envelope without recording."""
    agent_id = payload.get("agent_id", "default_agent")
    dial = payload.get("dial", 5)
    value_wei = payload.get("value_wei", 0)

    env = envelope_service.derive(dial)
    spent_today = envelope_service.get_spent_today(agent_id)

    breach = None
    if not env.active:
        breach = "clause:envelope_inactive_observe_mode"
    elif value_wei > env.per_tx_cap_wei:
        breach = f"clause:per_tx_cap_exceeded ({value_wei} > {env.per_tx_cap_wei})"
    elif spent_today + value_wei > env.daily_cap_wei:
        breach = f"clause:daily_cap_exceeded ({spent_today + value_wei} > {env.daily_cap_wei})"

    return {
        "allowed": breach is None,
        "breach_clause": breach,
        "per_tx_cap_wei": env.per_tx_cap_wei,
        "daily_cap_wei": env.daily_cap_wei,
        "remaining_daily_wei": max(0, env.daily_cap_wei - spent_today),
        "cooldown_sec": env.cooldown_sec,
        "requires_human_gate": value_wei > env.human_gate_above_wei,
        "requires_quorum": value_wei > env.quorum_above_wei
    }
