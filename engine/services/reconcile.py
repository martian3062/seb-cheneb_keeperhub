import time
from typing import Dict, List, Any, Optional
from engine.models import ReconcileReport, Verdict
from engine.services.keeperhub import keeperhub_client
from engine.services.ledger import ledger_service

_ALARM_ACTIVE = False
_LAST_REPORT: Optional[ReconcileReport] = None

class ReconcileService:
    async def sweep(self, since: float = 0.0) -> ReconcileReport:
        global _ALARM_ACTIVE, _LAST_REPORT

        executed = await keeperhub_client.get_audit_trail(since)
        allowed_decisions = {
            d.intent_id: d for d in ledger_service.list_decisions(verdict=Verdict.ALLOW, limit=1000)
        }

        matched = []
        orphans = []
        ghosts = []

        for entry in executed:
            decision = allowed_decisions.pop(entry.reference, None)
            if decision is None:
                # Executed without matching ALLOW — Alarm!
                orphans.append({
                    "reference": entry.reference,
                    "tx_hash": entry.tx_hash,
                    "target": entry.target,
                    "value_wei": entry.value_wei,
                    "timestamp": entry.timestamp,
                    "reason": "executed_without_matching_allow"
                })
            else:
                matched.append({
                    "intent_id": decision.intent_id,
                    "tx_hash": entry.tx_hash,
                    "value_wei": entry.value_wei,
                    "timestamp": entry.timestamp
                })

        ghosts = [
            {"intent_id": d.intent_id, "decided_at": d.decided_at} for d in allowed_decisions.values()
        ]

        alarm_raised = len(orphans) > 0
        _ALARM_ACTIVE = alarm_raised

        report = ReconcileReport(
            swept_at=time.time(),
            matched_count=len(matched),
            orphan_count=len(orphans),
            ghost_count=len(ghosts),
            matched=matched,
            orphans=orphans,
            ghosts=ghosts,
            alarm_raised=alarm_raised
        )
        _LAST_REPORT = report
        return report

    def is_alarm_active(self) -> bool:
        return _ALARM_ACTIVE

    def get_last_report(self) -> Optional[ReconcileReport]:
        return _LAST_REPORT

reconcile_service = ReconcileService()
