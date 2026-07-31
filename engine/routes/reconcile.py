from fastapi import APIRouter, Body
from typing import Dict, Any
from engine.services.reconcile import reconcile_service
from engine.services.keeperhub import keeperhub_client

router = APIRouter(prefix="/api/reconcile", tags=["Reconciliation"])

@router.post("/sweep")
async def sweep_reconciliation():
    """Runs reconciliation sweep comparing KeeperHub audit trail against SEB-CHENEB decision log."""
    report = await reconcile_service.sweep()
    return {"report": report.model_dump()}

@router.post("/inject-orphan")
async def inject_orphan_endpoint(payload: Dict[str, Any] = Body(...)):
    """Injects an unapproved transaction directly into KeeperHub audit trail to trigger reconciliation alarm."""
    target = payload.get("target", "0x9999999999999999999999999999999999999999")
    value_wei = payload.get("value_wei", 5 * 10**18)

    orphan = keeperhub_client.inject_orphan_transaction(target, value_wei)
    report = await reconcile_service.sweep()
    return {
        "success": True,
        "message": "Orphan transaction injected into KeeperHub audit trail",
        "orphan": orphan.model_dump(),
        "reconcile_report": report.model_dump()
    }

@router.get("/status")
async def reconcile_status():
    """Returns status of reconciliation engine and alarm state."""
    return {
        "alarm_active": reconcile_service.is_alarm_active(),
        "last_report": reconcile_service.get_last_report().model_dump() if reconcile_service.get_last_report() else None
    }
