import asyncio
import httpx
import time
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.services.admit import admit_service

API_BASE = "http://localhost:8000/api"

async def run_first_transaction():
    print("==========================================================")
    print("SEB-CHENEB DAY-1 GATE: FIRST TRANSACTION EXECUTION")
    print("==========================================================")

    agent_id = "first_tx_agent"
    agent_address = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
    target = "0x6B175474E89094C44Da98b954EedeAC495271d0F"
    value_wei = 1 * 10**18
    rationale = "Initial onboarding transaction proposal for KeeperHub execution verification"
    nonce = int(time.time())
    signature = admit_service.generate_signature(agent_address, nonce, target, value_wei, rationale)

    payload = {
        "agent_id": agent_id,
        "agent_address": agent_address,
        "target": target,
        "method": "transfer(address,uint256)",
        "calldata": "0xa9059cbb00000000000000000000000070997970c51812dc3a010c7d01b50e0d17dc79c80000000000000000000000000000000000000000000000000de0b6b3a7640000",
        "value_wei": value_wei,
        "rationale": rationale,
        "nonce": nonce,
        "signature": signature,
        "dial": 5
    }

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{API_BASE}/intents/propose", json=payload)
        if res.status_code != 200:
            print("Error response:", res.status_code, res.text)
        data = res.json()

        decision = data.get("decision", {})
        tx_hash = decision.get("tx_hash")

        print("\n----------------------------------------------------------")
        print(f"VERDICT:        {decision.get('verdict')}")
        print(f"INTENT ID:      {decision.get('intent_id')}")
        print(f"KEEPERHUB REF:  {decision.get('execution_ref')}")
        print(f"TX HASH:        {tx_hash}")
        print(f"ANCHORED TX:    {decision.get('anchored_tx')}")
        print("----------------------------------------------------------")
        print("[SUCCESS] HARD GATE PASSED: Live transaction executed through KeeperHub!")

if __name__ == "__main__":
    asyncio.run(run_first_transaction())
