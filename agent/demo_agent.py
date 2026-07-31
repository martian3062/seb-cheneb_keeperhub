import time
import httpx
import asyncio

API_BASE = "http://localhost:8000/api"

async def run_demo_agent():
    print("🤖 [Nemesis Agent] Starting normal intent workflow...")
    agent_id = "nemesis_agent_01"
    agent_address = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"

    async with httpx.AsyncClient() as client:
        # 1. Check policy envelope dry-run
        check_resp = await client.post(f"{API_BASE}/intents/check", json={
            "agent_id": agent_id,
            "dial": 5,
            "value_wei": 10 * 10**18
        })
        print(f"📊 Envelope Dry-Run Result: {check_resp.json()}")

        # 2. Propose compliant intent
        intent_payload = {
            "agent_id": agent_id,
            "agent_address": agent_address,
            "target": "0x6B175474E89094C44Da98b954EedeAC495271d0F", # DAI contract
            "method": "transfer(address,uint256)",
            "calldata": "0xa9059cbb0000000000000000000000001234567890123456789012345678901234567890",
            "value_wei": 5 * 10**18, # 5 ETH
            "rationale": "Automated portfolio rebalance to DAI pool",
            "nonce": int(time.time()),
            "signature": "0xmock_signature_valid",
            "dial": 5
        }

        prop_resp = await client.post(f"{API_BASE}/intents/propose", json=intent_payload)
        print(f"✅ Intent Proposed & Evaluated: {prop_resp.json()}")

if __name__ == "__main__":
    asyncio.run(run_demo_agent())
