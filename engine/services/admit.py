import hmac
import hashlib
import time
from typing import Dict, Any, Optional
from engine.models import Agent

# In-memory storage for nonces and agent credentials (for demo/standalone mode)
_SEEN_NONCES: Dict[str, float] = {}
_AGENT_SECRET_KEY = "seb_cheneb_secret_key_888"
REPLAY_WINDOW_SEC = 300

class AdmitService:
    def __init__(self, secret_key: str = _AGENT_SECRET_KEY):
        self.secret_key = secret_key

    def generate_signature(self, agent_address: str, nonce: int, target: str, value_wei: int, rationale: str) -> str:
        payload = f"{agent_address}:{nonce}:{target}:{value_wei}:{rationale}"
        return hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()

    def verify(self, raw_intent: Dict[str, Any], agent: Agent) -> bool:
        """Stage 1 ADMIT — identity verification, HMAC signature check, replay guard & nonce."""
        agent_address = raw_intent.get("agent_address", "")
        nonce = raw_intent.get("nonce", 0)
        signature = raw_intent.get("signature", "")
        target = raw_intent.get("target", "")
        value_wei = raw_intent.get("value_wei", 0)
        rationale = raw_intent.get("rationale", "")

        if not agent_address or not signature:
            return False

        # 1. Nonce replay guard
        nonce_key = f"{agent_address}:{nonce}"
        current_time = time.time()
        if nonce_key in _SEEN_NONCES:
            return False
        
        # Clean expired nonces
        expired_keys = [k for k, v in _SEEN_NONCES.items() if current_time - v > REPLAY_WINDOW_SEC]
        for k in expired_keys:
            del _SEEN_NONCES[k]

        # 2. Check HMAC signature
        expected_sig = self.generate_signature(agent_address, nonce, target, value_wei, rationale)
        if not hmac.compare_digest(expected_sig, signature):
            return False

        _SEEN_NONCES[nonce_key] = current_time
        return True

admit_service = AdmitService()
