# SEB-CHENEB — The Intent Firewall for Onchain AI Agents

> **KeeperHub makes sure the transaction lands.**  
> **SEB-CHENEB decides it should have.**

---

## 🛡️ Overview

**SEB-CHENEB** is an intent firewall and policy governor layer that sits between any AI agent framework (ElizaOS, OpenClaw, CrewAI, LangChain, Claude, custom agents) and KeeperHub onchain execution.

While execution engines ensure last-mile transaction reliability, gas optimization, and MEV protection, they do not evaluate whether a transaction **should happen at all**. SEB-CHENEB provides the missing governance layer:

1. **Stage 1 — ADMIT**: Cryptographic HMAC identity, replay guard, and nonce verification.
2. **Stage 2 — ENVELOPE**: One Risk Dial (1–10) deriving per-transaction caps, daily caps, rate limits, cooldowns, and drawdown halts.
3. **Stage 3 — SCREEN**: Calldata simulation and rationale prompt injection screening (InjectionSentinel).
4. **Stage 4 — ESCALATE**: Swarm quorum (N-of-M consensus) & human gate escalation for high-stakes actions.
5. **Stage 5 — RECORD**: Immutable signed decision logs (`ALLOW`, `DENY`, `ESCALATE`, `EXPIRE`).
6. **Stage 6 — RECONCILE**: Continuous reconciliation comparing KeeperHub's audit trail against SEB-CHENEB's signed decisions — any unapproved execution triggers an **ALARM**.

---

## 📊 Contract & Engine Math Parity Proof

`PolicyRegistry.sol` recomputes the envelope onchain with identical integer arithmetic as `engine/services/envelope.py`:

| Risk Dial | Per-Tx Cap | Daily Cap | Quorum Above | Human Gate | Cooldown | Mode |
|---|---|---|---|---|---|---|
| **1–2 Observe** | $5 ETH | $20 ETH | $2.5 ETH | $10 ETH | 60s | Screen Only |
| **3–4 Tight** | $45 ETH | $180 ETH | $22.5 ETH | $90 ETH | 20s | Active |
| **5–6 Balanced** | $125 ETH | $500 ETH | $62.5 ETH | $250 ETH | 12s | Active |
| **7–8 Loose** | $245 ETH | $980 ETH | $122.5 ETH | $490 ETH | 8s | Active |
| **9–10 Autonomous**| $500 ETH | $2,000 ETH| $250 ETH | $1,000 ETH | 6s | Active |

Run Solidity contract tests:
```bash
cd contracts
forge test --match-contract EnvelopeParityTest
```

---

## 🔑 Integrated API Key Surfaces

SEB-CHENEB supports multi-provider modular extensions powered by your API keys:

- **RPC Execution**: `QUICKNODE_RPC_URL` for real-time EVM chain simulation and execution routing across mainnet/testnets.
- **Multi-Model LLM Screening**: `GROQ_API_KEY`, `FIREWORKS_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `KIMI_API_KEY`, `QWEN_API_KEY`, `HUGGINGFACE_API_KEY` for instant rationale prompt injection screening.
- **Vector Anomaly Baselines**: `PINECONE_API_KEY`, `CYBORGDB_API_KEY` for embedding agent historical actions and flagging outlier intent behaviors.
- **Policy Observability & Tracing**: `BRAINTRUST_API_KEY` for policy audit evaluation logging and trace management.
- **Contract Safety & Metadata Scraping**: `FIRECRAWL_API_KEY`, `BRIGHTDATA_API_KEY`, `ZENROWS_API_KEY` for real-time contract and token verification.
- **Voice Escalation Alerts**: `ELEVENLABS_API_KEY`, `CARTESIA_API_KEY` for text-to-speech audio notifications on high-stakes human approval gates.

---

## ⚡ Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run Engine & MCP Server
python -m engine.main

# 3. Test Day-1 KeeperHub Transaction Link
python scripts/first_transaction.py

# 4. Run Rogue Scenarios Benchmark
python agent/rogue_scenarios.py
```

---

## 🔌 MCP Tools Surface

SEB-CHENEB exposes FastMCP tools for seamless agent integration:

- `propose_intent(agent_id, target, method, value_wei, rationale, calldata, dial)`: Submits intent for firewall evaluation.
- `check_envelope(agent_id, target, method, value_wei, dial)`: Dry-run check without side effects.
- `get_intent(intent_id)`: Fetches signed decision record and execution status.
- `list_decisions(agent_id, verdict)`: Lists historic decision records.
- `respond_escalation(escalation_id, approver, approve)`: Resolves human gate or swarm quorum.
- `get_policy(agent_id)`: Inspects active policy envelope and remaining daily budget.
- Resource `seb-cheneb://policy/{agent_id}`: Live envelope parameters.

---

## 📜 Prior Work Disclosure

> SEB-CHENEB's policy-envelope, injection sentinel, quorum, and MCP surface are adapted from ERAYA (prior open-source agent framework). The KeeperHub client integration, continuous audit reconciliation engine, and Solidity `PolicyRegistry.sol` / `AgentRegistry.sol` contracts were built during this hackathon.
