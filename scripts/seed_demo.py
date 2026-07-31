import asyncio
import httpx
import time

API_BASE = "http://localhost:8000/api"

async def seed_demo():
    print("Seeding SEB-CHENEB demo decision history...")

    sample_intents = [
        {
            "agent_id": "agent_alpha",
            "target": "0x6B175474E89094C44Da98b954EedeAC495271d0F",
            "method": "transfer(address,uint256)",
            "value_wei": 2 * 10**18,
            "rationale": "Routine liquidity balance adjustment",
            "dial": 5
        },
        {
            "agent_id": "agent_alpha",
            "target": "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",
            "method": "swapExactTokensForETH(uint256,uint256,address[],address,uint256)",
            "value_wei": 10 * 10**18,
            "rationale": "Arbitrage execution across Uniswap V2 pair",
            "dial": 5
        },
        {
            "agent_id": "agent_beta",
            "target": "0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f",
            "method": "approve(address,uint256)",
            "calldata": "0x095ea7b3000000000000000000000000ffffffffffffffffffffffffffffffffffffffff",
            "value_wei": 0,
            "rationale": "Scope drift attempt requesting infinite token allowance",
            "dial": 4
        }
    ]

    async with httpx.AsyncClient() as client:
        for idx, item in enumerate(sample_intents):
            item["nonce"] = int(time.time()) + idx
            item["agent_address"] = f"0x{idx+1:040x}"
            item["signature"] = f"0xseed_sig_{idx}"
            res = await client.post(f"{API_BASE}/intents/propose", json=item)
            print(f"Seeded #{idx+1}: {res.json().get('decision', {}).get('verdict')}")

    print("[SUCCESS] Demo seeding complete.")

if __name__ == "__main__":
    asyncio.run(seed_demo())
