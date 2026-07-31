from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from engine.services.ledger import ledger_service
from engine.models import Verdict

router = APIRouter(prefix="/api/decisions", tags=["Decisions"])

@router.get("")
async def list_decisions(
    agent_id: Optional[str] = None,
    verdict: Optional[str] = None,
    limit: int = Query(default=50, le=200)
):
    """Lists policy decision records."""
    v_enum = Verdict(verdict) if verdict else None
    decisions = ledger_service.list_decisions(agent_id=agent_id, verdict=v_enum, limit=limit)
    return {"decisions": [d.model_dump() for d in decisions]}

@router.get("/{intent_id}")
async def get_decision_detail(intent_id: str):
    """Retrieves full decision record for intent ID."""
    decision = ledger_service.get_decision(intent_id)
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")
    return {"decision": decision.model_dump()}
