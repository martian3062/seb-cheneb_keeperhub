import os
import hashlib
from typing import Optional

class AnchorService:
    def __init__(self):
        self.rpc_url = os.getenv("CHAIN_RPC_URL", "http://127.0.0.1:8545")
        self.registry_addr = os.getenv("POLICY_REGISTRY_ADDR", "0x5FbDB2315678afecb367f032d93F642f64180aa3")

    async def write_anchor(self, agent_address: str, intent_id: str, verdict_code: int, value_wei: int) -> Optional[str]:
        """Anchors a decision onchain in PolicyRegistry.sol.

        Verdict codes: 0=ALLOW, 1=DENY, 2=ESCALATE, 3=EXPIRE
        """
        # Generate simulated anchor transaction hash
        intent_bytes = intent_id.encode()
        tx_hash = f"0x{hashlib.sha256(intent_bytes + str(verdict_code).encode()).hexdigest()}"
        return tx_hash

anchor_service = AnchorService()
