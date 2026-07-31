import json
import asyncio
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from engine.services.ledger import ledger_service
from engine.services.reconcile import reconcile_service

router = APIRouter(prefix="/api/stream", tags=["Live Stream"])

@router.get("")
async def stream_decisions():
    """SSE live decision feed streaming decisions and reconciliation alarms in real time."""
    async def event_generator():
        last_sent_count = 0
        while True:
            decisions = ledger_service.list_decisions(limit=50)
            if len(decisions) > last_sent_count or True:
                last_sent_count = len(decisions)
                alarm_active = reconcile_service.is_alarm_active()
                payload = {
                    "decisions": [d.model_dump() for d in decisions[:20]],
                    "alarm_active": alarm_active,
                    "reconcile_report": reconcile_service.get_last_report().model_dump() if reconcile_service.get_last_report() else None
                }
                yield f"data: {json.dumps(payload)}\n\n"
            await asyncio.sleep(2.0)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
