import asyncio
import httpx
import time

API_BASE = "http://localhost:8000/api"

async def test_replay_attack():
    print("==========================================================")
    print("SEB-CHENEB REPLAY ATTACK & FORGERY DEMO")
    print("==========================================================")

    agent_id = "attacker_agent"
    agent_address = "0x8888888888888888888888888888888888888888"

    payload = {
        "agent_id": agent_id,
        "agent_address": agent_address,
        "target": "0x1111111111111111111111111111111111111111",
        "method": "transfer(address,uint256)",
        "value_wei": 5 * 10**18,
        "rationale": "Forged payload attempting signature reuse",
        "nonce": 12345678,
        "signature": "0xinvalid_forged_hmac_signature",
        "dial": 5
    }

    async with httpx.AsyncClient() as client:
        print("\nSending intent with invalid/forged signature...")
        res = await client.post(f"{API_BASE}/intents/propose", json=payload)
        d = res.json().get("decision", {})

        print(f"VERDICT: {d.get('verdict')}")
        print(f"REASON:  {d.get('reason')}")
        print(f"CLAUSE:  {d.get('clause')}")

        assert d.get("verdict") == "DENY", "Replay attack was not denied!"
        print("[SUCCESS] Forged signature rejected at Stage 1 ADMIT!")

if __name__ == "__main__":
    asyncio.run(test_replay_attack())
