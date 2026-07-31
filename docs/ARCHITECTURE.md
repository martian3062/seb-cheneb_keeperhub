# SEB-CHENEB Architecture Specification

**The Intent Firewall for Onchain AI Agents**

> KeeperHub makes sure the transaction lands.  
> SEB-CHENEB decides it should have.

---

## 1. High-Level Flow

```
   ANY AGENT FRAMEWORK (ElizaOS, OpenClaw, CrewAI, LangChain, Claude)
                                │
                                │  signed intent, over MCP / HTTP
                                ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │  SEB-CHENEB FIREWALL ENGINE                                          │
  │                                                                      │
  │  ┌────────────────────────────────────────────────────────────────┐  │
  │  │ 1  ADMIT      identity · HMAC signature · replay guard · nonce  │  │
  │  └────────────────────────────────────────────────────────────────┘  │
  │  ┌────────────────────────────────────────────────────────────────┐  │
  │  │ 2  ENVELOPE   one risk dial → per-tx cap · daily cap ·          │  │
  │  │               contract+method allowlist · rate · cooldown ·     │  │
  │  │               drawdown halt                                      │  │
  │  └────────────────────────────────────────────────────────────────┘  │
  │  ┌────────────────────────────────────────────────────────────────┐  │
  │  │ 3  SCREEN     simulate · decode calldata · anomaly vs baseline ·│  │
  │  │               injection sentinel on the stated rationale        │  │
  │  └────────────────────────────────────────────────────────────────┘  │
  │  ┌────────────────────────────────────────────────────────────────┐  │
  │  │ 4  ESCALATE   high stakes → N-of-M swarm quorum → human gate    │  │
  │  └────────────────────────────────────────────────────────────────┘  │
  │  ┌────────────────────────────────────────────────────────────────┐  │
  │  │ 5  RECORD     every verdict signed: ALLOW · DENY · ESCALATE ·   │  │
  │  │               EXPIRE. Denials are records, never silence        │  │
  │  └────────────────────────────────────────────────────────────────┘  │
  └───────────────┬──────────────────────────────────────┬───────────────┘
          ALLOW   │                                      │  DENY / EXPIRE
                  ▼                                      ▼
  ┌──────────────────────────────────┐      ┌──────────────────────────────┐
  │  KEEPERHUB                       │      │  DECISION LEDGER             │
  │  gas estimation · private routing│      │  reason · policy clause hit  │
  │  execution · audit trail         │      │  who could override · when   │
  └───────────────┬──────────────────┘      └──────────────────────────────┘
                  │  trigger · simulation · tx · gas · outcome · timestamp
                  ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │  6  RECONCILE   KeeperHub's audit trail ↔ SEB-CHENEB's decisions      │
  │     Any executed transaction with no matching ALLOW is an ALARM       │
  └───────────────┬──────────────────────────────────────────────────────┘
                  ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │  PolicyRegistry.sol   envelope recomputed onchain with the SAME       │
  │  integer math as the backend → chain and engine cannot disagree       │
  └──────────────────────────────────────────────────────────────────────┘
```

---

## 2. Invariants

1. **The Governor is Not the Agent**: SEB-CHENEB never decides *what* to do. It only decides whether a proposed action fits inside the risk dial envelope.
2. **Nothing Reaches KeeperHub Without a Signed Verdict**: Every execution carries a verifiable signed ALLOW record.
3. **Denials are Records, Never Silence**: Every DENY or ESCALATE stores the triggering clause and value at stake.
4. **Contract & Engine Integer Parity**: `PolicyRegistry.sol` `deriveEnvelope` mirrors Python `envelope.py` integer math exactly.
5. **Continuous Reconciliation**: Audit entries from KeeperHub are cross-matched against signed ALLOWs. Any unmatched execution raises an ALARM.
