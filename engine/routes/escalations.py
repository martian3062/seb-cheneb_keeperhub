from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, Optional
from engine.services.escalate import escalate_service
from engine.services.ledger import ledger_service
from engine.models import Verdict

router = APIRouter(prefix="/api/escalations", tags=["Escalations"])

@router.get("/pending")
async def list_pending_escalations():
    """Returns list of pending escalations awaiting human approval or swarm vote."""
    pending = escalate_service.list_pending()
    return {"escalations": [e.model_dump() for e in pending]}

@router.post("/respond")
async def respond_escalation(payload: Dict[str, Any] = Body(...)):
    """Resolves a pending escalation."""
    escalation_id = payload.get("escalation_id")
    approver = payload.get("approver", "human_operator")
    approve = payload.get("approve", True)
    note = payload.get("note", "Approved via Console UI")

    if not escalation_id:
        raise HTTPException(status_code=400, detail="escalation_id required")

    esc = escalate_service.respond(escalation_id, approver, approve, note)
    if not esc:
        raise HTTPException(status_code=404, detail="Escalation not found or inactive")

    # If escalation approved, update decision ledger
    if esc.status == "APPROVED":
        decision = ledger_service.get_decision(esc.intent_id)
        if decision:
            decision.verdict = Verdict.ALLOW
            decision.reason = f"Approved via escalation by {approver}"
            ledger_service.record(decision)

    return {"success": True, "escalation": esc.model_dump()}
