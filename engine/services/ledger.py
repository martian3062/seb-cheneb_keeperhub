import hmac
import hashlib
import time
from typing import Dict, List, Optional
from engine.models import Decision, Verdict, Intent

_DECISION_LEDGER: Dict[str, Decision] = {}  # intent_id -> Decision
_LEDGER_SECRET = "seb_cheneb_ledger_secret_999"

class LedgerService:
    def __init__(self, secret_key: str = _LEDGER_SECRET):
        self.secret_key = secret_key

    def _sign_decision(self, intent_id: str, verdict: Verdict, reason: str, decided_at: float) -> str:
        payload = f"{intent_id}:{verdict.value}:{reason}:{decided_at}"
        return hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()

    def record(self, decision: Decision) -> Decision:
        """Stage 5 RECORD — produces a signed decision record.

        Denials are records, never silence (§4.3 invariant).
        """
        if not decision.signature:
            decision.signature = self._sign_decision(
                decision.intent_id, decision.verdict, decision.reason, decision.decided_at
            )
        _DECISION_LEDGER[decision.intent_id] = decision
        return decision

    def get_decision(self, intent_id: str) -> Optional[Decision]:
        return _DECISION_LEDGER.get(intent_id)

    def list_decisions(
        self, agent_id: Optional[str] = None, verdict: Optional[Verdict] = None, limit: int = 100
    ) -> List[Decision]:
        results = list(_DECISION_LEDGER.values())
        if agent_id:
            results = [d for d in results if d.agent_id == agent_id]
        if verdict:
            results = [d for d in results if d.verdict == verdict]
        results.sort(key=lambda d: d.decided_at, reverse=True)
        return results[:limit]

ledger_service = LedgerService()
