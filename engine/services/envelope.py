import time
from typing import Dict, Optional, Tuple
from engine.models import Envelope, Intent

# Wei unit multiplier (1 ETH = 10^18 Wei)
ETHER = 10**18

# In-memory tracking for daily spending and last transaction timestamp per agent
_SPENT_TODAY: Dict[str, Tuple[int, float]] = {}  # agent_id -> (spent_wei, day_start_time)
_LAST_TX_TIME: Dict[str, float] = {}             # agent_id -> last_timestamp

class EnvelopeService:
    @staticmethod
    def derive(dial: int) -> Envelope:
        """SAME integer math as PolicyRegistry.sol.

        solidity:
        perTxCap       = uint256(dial) * uint256(dial) * 500 ether / 100;
        dailyCap       = perTxCap * 4;
        quorumAbove    = perTxCap / 2;
        humanGateAbove = perTxCap * 2;
        cooldownSec    = uint32(60 / dial);
        drawdownBps    = 500;
        active         = dial > 2;
        """
        if dial < 1 or dial > 10:
            raise ValueError("Dial must be between 1 and 10")

        per_tx_cap = (dial * dial * 500 * ETHER) // 100
        daily_cap = per_tx_cap * 4
        quorum_above = per_tx_cap // 2
        human_gate_above = per_tx_cap * 2
        cooldown_sec = 60 // dial
        drawdown_bps = 500
        active = dial > 2  # Dials 1-2 are Observe mode

        return Envelope(
            dial=dial,
            per_tx_cap_wei=per_tx_cap,
            daily_cap_wei=daily_cap,
            quorum_above_wei=quorum_above,
            human_gate_above_wei=human_gate_above,
            cooldown_sec=cooldown_sec,
            drawdown_bps=drawdown_bps,
            active=active,
        )

    def check(self, intent: Intent, env: Envelope, spent_today: int = 0) -> Optional[str]:
        """Checks if the intent breaches the policy envelope.

        Returns None if passed, or breach clause string if denied.
        """
        if not env.active:
            return "clause:envelope_inactive_observe_mode"

        if intent.value_wei > env.per_tx_cap_wei:
            return f"clause:per_tx_cap_exceeded (value: {intent.value_wei} > cap: {env.per_tx_cap_wei})"

        current_time = time.time()
        agent_id = intent.agent_id

        # Check daily cap
        spent, day_start = _SPENT_TODAY.get(agent_id, (0, current_time))
        if current_time - day_start > 86400:
            spent = 0
            day_start = current_time

        if spent + intent.value_wei > env.daily_cap_wei:
            return f"clause:daily_cap_exceeded (spent: {spent} + intent: {intent.value_wei} > limit: {env.daily_cap_wei})"

        # Check cooldown
        last_tx = _LAST_TX_TIME.get(agent_id, 0.0)
        if current_time - last_tx < env.cooldown_sec:
            remaining = int(env.cooldown_sec - (current_time - last_tx))
            return f"clause:cooldown_active (wait {remaining}s)"

        return None

    def record_spend(self, agent_id: str, value_wei: int):
        current_time = time.time()
        spent, day_start = _SPENT_TODAY.get(agent_id, (0, current_time))
        if current_time - day_start > 86400:
            spent = 0
            day_start = current_time
        _SPENT_TODAY[agent_id] = (spent + value_wei, day_start)
        _LAST_TX_TIME[agent_id] = current_time

    def get_spent_today(self, agent_id: str) -> int:
        current_time = time.time()
        spent, day_start = _SPENT_TODAY.get(agent_id, (0, current_time))
        if current_time - day_start > 86400:
            return 0
        return spent

envelope_service = EnvelopeService()
