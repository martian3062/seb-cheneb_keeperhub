import time
from typing import Dict, Optional, List
from engine.models import Escalation, EscalationKind, Intent, Envelope

_ESCALATIONS: Dict[str, Escalation] = {}

class EscalateService:
    def create_human_gate(self, intent: Intent, ttl_sec: int = 600) -> Escalation:
        esc = Escalation(
            intent_id=intent.id,
            kind=EscalationKind.HUMAN,
            required_votes=1,
            ttl_expires_at=time.time() + ttl_sec,
            resolution_note="Awaiting human approval gate for high-value execution"
        )
        _ESCALATIONS[esc.id] = esc
        return esc

    def create_swarm_quorum(self, intent: Intent, n: int = 2, m: int = 3, ttl_sec: int = 300) -> Escalation:
        esc = Escalation(
            intent_id=intent.id,
            kind=EscalationKind.QUORUM,
            required_votes=n,
            ttl_expires_at=time.time() + ttl_sec,
            resolution_note=f"Awaiting {n}-of-{m} swarm consensus quorum"
        )
        _ESCALATIONS[esc.id] = esc
        return esc

    def respond(self, escalation_id: str, approver: str, approve: bool, note: Optional[str] = None) -> Optional[Escalation]:
        esc = _ESCALATIONS.get(escalation_id)
        if not esc or esc.status != "PENDING":
            return None

        current_time = time.time()
        if current_time > esc.ttl_expires_at:
            esc.status = "EXPIRED"
            esc.resolved_at = current_time
            esc.resolution_note = "Escalation window expired before resolution"
            return esc

        if not approve:
            esc.status = "REJECTED"
            esc.resolved_at = current_time
            esc.resolution_note = note or f"Rejected by approver {approver}"
            return esc

        if approver not in esc.approvers:
            esc.approvers.append(approver)
            esc.received_votes += 1

        if esc.received_votes >= esc.required_votes:
            esc.status = "APPROVED"
            esc.resolved_at = current_time
            esc.resolution_note = note or "Escalation quorum reached & approved"

        return esc

    def get_escalation(self, escalation_id: str) -> Optional[Escalation]:
        esc = _ESCALATIONS.get(escalation_id)
        if esc and esc.status == "PENDING" and time.time() > esc.ttl_expires_at:
            esc.status = "EXPIRED"
            esc.resolved_at = time.time()
        return esc

    def list_pending(self) -> List[Escalation]:
        current_time = time.time()
        pending = []
        for esc in _ESCALATIONS.values():
            if esc.status == "PENDING":
                if current_time > esc.ttl_expires_at:
                    esc.status = "EXPIRED"
                    esc.resolved_at = current_time
                else:
                    pending.append(esc)
        return pending

escalate_service = EscalateService()
