# SEB-CHENEB — Build Spec

**The intent firewall for onchain agents.**

> KeeperHub makes sure the transaction lands.
> SEB-CHENEB decides it should have.

> **Target** · KeeperHub — Agents Onchain Hackathon (DoraHacks)
> **Build phase** · 27 Jul → 13 Aug 2026
> **Deadline** · **13 Aug 2026, 12:00 UTC+2** ≈ 15:30 IST
> **Judging** · 13–20 Aug · winners announced 20 Aug
> **Prizes** · Grand Prize (one overall ranking, top 3) **+ stackable $1,000 bounty pool**
> **Effort** · ~34 h new work · ≈70 h equivalent already exists in prior repos (see §6)

*If SEB-CHENEB carries a specific meaning you want surfaced, it belongs in the tagline slot above —
tell me and I'll rewrite that line.*

---

## ⚠️ Verify before you build

Two things in this spec are written from KeeperHub's public summary, not from hands-on use. Confirm
both in the first hour:

```bash
# 1 — the MCP surface: what tools does KeeperHub actually expose?
open https://docs.keeperhub.com/ai-tools/mcp-server

# 2 — the wallet / payment surface: x402 vs MPP routing, Tempo, Stripe
open https://docs.keeperhub.com/ai-tools/agentic-wallet
```

**Where the docs and this spec disagree, the docs win.** Then join the builder channel — they hold
weekly office hours for the whole build phase, and an early question there costs you nothing.

### The one hard gate

> Your submission must include **a link to a real transaction your agent executed via KeeperHub.**

No transaction link, no judging. Everything in this spec is subordinate to producing that link.
Get a trivial transaction executing end-to-end on **day 1**, before you write any policy logic.

**Confirm immediately:** does a testnet transaction satisfy the requirement, or must it be mainnet?
They advertise gas sponsorship on mainnet Ethereum, which implies mainnet is expected. Ask in the
builder channel on day one — the answer changes your entire risk profile.

### Known KeeperHub capabilities

| Capability | Detail |
|---|---|
| MCP server / CLI | How agents discover and call execution capabilities natively |
| x402 / MPP | Pay-per-execution over HTTP, settled onchain, indexed on x402scan.com; dual-protocol auto-routing; Tempo and Stripe for autonomous payments |
| Smart gas estimation | Adapts to congestion, exponential backoff, so transactions execute instead of sticking |
| Private routing | MEV protection via non-public submission paths |
| Audit trail | Per action: **trigger · simulation result · submitted transaction · gas used · outcome · timestamp** |
| Gas sponsorship | Mainnet Ethereum |
| Licence | Open source — you can inspect exactly what runs your execution |

---

## 1. The pitch

### The gap

KeeperHub states its own scope precisely: *execution and reliability* — the last mile between what an
agent decides and a transaction that lands. Gas, MEV, observability, guarantees. "Agents can think,
KeeperHub lets them act."

What it deliberately does **not** do — and what nothing in the agent stack does today — is decide
whether the transaction **should happen at all**.

That gap is where money is lost. Not in a stuck transaction, but in a transaction that executed
perfectly and should never have been submitted:

| Failure | What it looks like |
|---|---|
| **Scope drift** | Agent was scoped to rebalance a position; a chain of reasoning ends with it approving an unlimited allowance |
| **Prompt injection** | A poisoned data source persuades the agent that transferring the treasury is the correct next action. The reasoning is coherent. The transaction is valid. It executes |
| **Cumulative drain** | Fifty individually-reasonable transactions inside one hour. No single one trips a limit |
| **Silent denial** | Something stops the transaction, and there is no record of what, or why, or who could have overridden it |

Execution reliability does not help with any of these. They all execute cleanly.

### The thesis

**An autonomous agent moving real value needs a governor, and the governor must be separate from the
agent that it governs.** An agent cannot be trusted to bound itself — its own reasoning is the
attack surface.

SEB-CHENEB is that governor: a policy layer that sits between *any* agent framework and KeeperHub,
turning every intent into a decision that is bounded, screened, escalated when it matters, recorded
whether it passes or fails, and reconcilable against what actually happened onchain.

### Why it fits this hackathon specifically

The organisers say plainly that they do not replace agent frameworks and do not compete with them —
they are the infrastructure agents plug into. SEB-CHENEB extends that same line one layer up. It
makes KeeperHub more useful rather than routing around it, and it is the layer that *every* other
submission in the field implicitly needs.

Of 346 hackers, most will build an agent that does one thing through KeeperHub. This is the thing
they should all have been sitting behind.

### Positioning line

> Every other submission asks: can my agent do this onchain?
> SEB-CHENEB asks: should it have been allowed to?

---

## 2. Judging alignment

Explicit signals from the organisers:

| Their signal | SEB-CHENEB's answer |
|---|---|
| "A working transaction that executes through KeeperHub beats a polished demo that never touches a chain" | Day-1 priority is a live transaction link. Policy logic comes second |
| "Make sure to build something that runs" | Public URL + MCP endpoint + a real tx hash |
| "Every project must use KeeperHub as its onchain execution layer" | Every approved intent executes through KeeperHub. Nothing bypasses it |
| "Bring any agent framework you like" | Framework-agnostic by construction — MCP in, KeeperHub out |
| Bounty: best onboarding UX, zero → first transaction faster | §17 — ship a merged PR alongside the main build |

⚠️ **Judging weights were not in the material I could retrieve.** Read the criteria section on the
DoraHacks page and re-weight §14 accordingly before you start.

---

## 3. Architecture

```
   ANY AGENT FRAMEWORK
   ElizaOS · OpenClaw · Hermes · CrewAI · LangChain · AutoGPT · your own
                              │
                              │  signed intent, over MCP
                              ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │  SEB-CHENEB                                                          │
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

## 4. Design invariants

Six decisions. Keep them and the rest of the architecture follows.

### 4.1 The governor is not the agent

SEB-CHENEB never reasons about *what to do*. It only decides whether a proposed action is inside the
envelope. The agent's reasoning is untrusted input — including its stated rationale, which is
treated as a potential injection vector, not as evidence.

### 4.2 Nothing reaches KeeperHub without a verdict

There is no bypass path, no "admin skip", no direct-execute mode. If it executed, there is a signed
ALLOW with a matching ID. That property is what makes §4.6 possible.

### 4.3 A denial is a record, not a silence

Every DENY and ESCALATE is stored with the clause that triggered it, the value at stake, and who had
authority to override. Silent refusal is the failure mode that makes agent systems untrustworthy —
the operator can't tell "blocked" from "broken".

### 4.4 Chain and engine compute the same number

`PolicyRegistry.sol` recomputes the envelope from the same integer math as the backend. If they ever
disagree, that is a bug and it surfaces loudly rather than being resolved in the backend's favour.

*You already built exactly this in ERAYA's Odra `TradePolicy` on Casper. This is a port, not a design.*

### 4.5 Escalation is bounded in time

An ESCALATE that no one answers becomes EXPIRE, not a pending transaction hanging forever. Every
escalation carries a TTL and a defined terminal state.

### 4.6 Reconciliation is continuous, and mismatches are alarms

KeeperHub's audit trail records trigger, simulation result, submitted transaction, gas used, outcome
and timestamp. SEB-CHENEB matches every one of those against its own decision log. **Any executed
transaction without a matching ALLOW raises an alarm.**

This is the closing move of the whole design, and it is a genuinely strong demo beat.

---

## 5. The risk dial

One control derives the whole envelope — the ERAYA / Quant Desk pattern, already built and demoed.

| Dial | Per-tx cap | Daily cap | Allowlist | Quorum above | Human gate | Cooldown |
|---|---|---|---|---|---|---|
| 1–2 **Observe** | $0 | $0 | — | — | all | — |
| 3–4 **Tight** | $50 | $200 | strict | $25 | > $100 | 60 s |
| 5–6 **Balanced** | $500 | $2,000 | curated | $250 | > $1,000 | 30 s |
| 7–8 **Loose** | $5,000 | $20,000 | broad | $2,500 | > $10,000 | 10 s |
| 9–10 **Autonomous** | $50,000 | $200,000 | broad | $25,000 | drawdown only | 0 |

Dial 1–2 **Observe** is worth building first and worth showing in the demo: every intent is screened
and recorded, nothing executes. It is how a team would actually adopt this — run it in shadow mode
against a live agent for a week before letting it approve anything. That is a real adoption story,
not a hackathon flourish.

Drawdown halt applies at every level and cannot be dialled off.

---

## 6. Reuse inventory — what already exists

You asked to reuse wherever possible. **Roughly two-thirds of SEB-CHENEB is already written.**
This is the highest-reuse project you have looked at.

### 6.1 ERAYA — the spine — ~40 h equivalent

| Take | Becomes | State |
|---|---|---|
| **GuardianAgent** — PolicyAuditor, InjectionSentinel, AuditSigner | Stages 2, 3 and 5 — the entire screening and recording layer | Built, demoed |
| **HMAC-verified A2A identity** — forged messages rejected | Stage 1 ADMIT | Built |
| **Risk dial 1–10 → policy envelope** (position cap, SL/TP, trade budget, cooldown, drawdown halt), Guardian-enforced per trade | §5 dial, near-verbatim | Built, demoed |
| **Swarm quorum for high-stakes execution** | Stage 4 ESCALATE | Built |
| **MCP server — 8 tools + 2 resources, callable from Claude** | §8 MCP surface. KeeperHub wants agents to discover capabilities over MCP; you have shipped an MCP server before | Built |
| **3-tier fallback cascade** | Execution retry policy above KeeperHub's own backoff | Built |
| **OpenTelemetry → Jaeger** | Decision tracing | Built |
| **Live attack-console demo** (forged messages rejected on camera) | The demo's injection beat, §16 | Built |
| **Odra `TradePolicy`** — risk envelope recomputed onchain with the same integer math as the backend | `PolicyRegistry.sol` — ⚠️ **port Casper/Rust → Solidity** | Design done, port needed |
| **Odra `AgentRegistry`** — onchain agent identity + reputation | `AgentRegistry.sol` — same port | Design done, port needed |
| Django 5.2 + Channels · Next.js 15 / React 19 / Tailwind v4 / react-flow | Backend + console. **react-flow already renders your swarm graph** — reuse it for the decision graph | Built |

### 6.2 ERAYA × BRAINWAVE — ~10 h — and a consolidation opportunity

Your x402 track build is a decorator/middleware that turns any MCP server into an x402-paid one
(USDC on Base) with batch settlement and verifiable receipts.

KeeperHub ships **x402 / MPP with dual-protocol routing** natively. The overlap is close to total.

**Two options:**

| Option | Shape |
|---|---|
| **Consolidate** | One spine, two submissions: SEB-CHENEB for KeeperHub (governance framing), BRAINWAVE for x402 (monetisation framing). Same core, different write-up and demo |
| **Layer** | SEB-CHENEB *is* a paid MCP service — agents pay per policy decision via x402, settled through KeeperHub, receipts verifiable. Governance becomes a metered service |

The layered version is more interesting and costs almost nothing extra, because both halves exist.
Check each hackathon's rules on submitting related work to more than one event before you decide.

### 6.3 Nemesis — the demo agent — ~6 h

Your LLM-to-on-chain agent becomes the thing being governed. Do **not** rebuild an agent for the
demo — you need one that proposes intents, including bad ones, on cue.

### 6.4 KAVACHA — the framing

The security/consent layer, already realised inside ERAYA as GuardianAgent. SEB-CHENEB is the same
idea pointed at onchain execution. Reuse the vocabulary and the "agents propose, humans commit"
invariant that runs through all your work — it is the one-line thesis of this entire project.

### 6.5 Giani — operational patterns — ~4 h

| Take | Becomes |
|---|---|
| Approval-gate pattern — human clears every gate, the system never acts alone | Stage 4 human gate |
| Safe demo mode — visibly fictional seeds, never a placeholder passed off as real | `seed_demo.py` |
| Secrets live only in the API environment, never in `VITE_*`, notebooks or Git | Key hygiene, non-negotiable in a project that holds wallet credentials |

### 6.6 Prior architecture decisions — reuse the reasoning, not just the code

| Decision | Applies here as |
|---|---|
| SSE for one-way live views — no sticky sessions, free reconnect, Redis pub/sub fanout, server-side downsampling | The live decision feed |
| Idempotency key on submit; DLQ after N retries; TTL on results | Intent submission and escalation TTL (§4.5) |
| Redis token-bucket rate limiter, atomic via Lua, keyed on API key not IP, `429` + `Retry-After` | Per-agent rate limiting in the envelope |

### 6.7 Do not reuse

Trinity · WIMP · GNSS · KSHAMA · GigaTIME · Tommy · UE5 game · ORISIS.

ORISIS is the closest call — it is also blockchain, also yours, also in flight. But its TEE
batch-netting has nothing to do with policy governance, and pulling it in would blur both entries.

### 6.8 Disclose it

> SEB-CHENEB's guardian, policy-envelope, quorum and MCP layers are adapted from ERAYA, my own
> open-source agent framework; the onchain policy contract is a Solidity port of ERAYA's Odra
> `TradePolicy` on Casper. Both are prior personal work, re-pointed for this hackathon. The
> KeeperHub integration, the reconciliation engine and the Solidity contracts were built during the
> build phase.

Check the hackathon's stance on pre-existing work and state the split plainly either way. Every
serious hackathon accepts reused personal infrastructure; none of them accept it undisclosed.

---

## 7. Stack

| Layer | Choice | Source |
|---|---|---|
| Execution | **KeeperHub** — MCP server / CLI, gas estimation, private routing, audit trail | required |
| Policy engine | Python — FastAPI or Django 5.2 + Channels | ERAYA |
| MCP surface | MCP server exposing the intent tools (§8) | ERAYA (8 tools + 2 resources) |
| Contracts | Solidity — `PolicyRegistry.sol`, `AgentRegistry.sol` | port from Odra |
| Chain | EVM — confirm mainnet vs testnet in the builder channel | — |
| Payments | x402 / MPP via KeeperHub | BRAINWAVE overlap |
| Console | Next.js 15 / React 19 / Tailwind v4 / **react-flow** | ERAYA |
| Live feed | SSE over Redis pub/sub | prior design |
| State | Postgres or SQLite + Redis | ERAYA |
| Tracing | OpenTelemetry → Jaeger | ERAYA |
| Demo agent | **Nemesis** | prior build |
| LLM tiers | Groq / Fireworks fast tier; Claude for rationale screening | your credits |

**Deliberately excluded:** every generative-media tool, every vector DB, every scraper. This project
touches money; a lean dependency list is part of the pitch.

---

## 8. MCP tool surface

The interface any agent framework talks to. Keep it small — six tools, one resource.

| Tool | Input | Returns |
|---|---|---|
| `propose_intent` | `{target, method, args, value, chain, rationale, agent_sig}` | `{intent_id, verdict, reason, tx_hash?, escalation_id?}` |
| `check_envelope` | `{target, method, value}` | Dry-run — would this pass? No side effects, no record |
| `get_intent` | `{intent_id}` | Full decision record + KeeperHub execution status |
| `list_decisions` | `{agent_id?, verdict?, since?}` | Decision history |
| `respond_escalation` | `{escalation_id, approve, note, approver_sig}` | Resolves a pending escalation |
| `get_policy` | `{agent_id}` | Current envelope + remaining daily budget |

**Resource:** `seb-cheneb://policy/{agent_id}` — the live envelope, readable by the agent so a
well-behaved one can self-limit before proposing.

`check_envelope` matters more than it looks. It lets an agent ask permission before committing to a
plan, which is the difference between a governor and a wall. Demo it.

---

## 9. `PolicyRegistry.sol`

Minimum viable onchain policy. Port of ERAYA's Odra `TradePolicy`.

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @notice Onchain source of truth for an agent's execution envelope.
/// The backend MUST compute identical values with identical integer math.
/// Divergence is a bug, and it surfaces here rather than being silently resolved off-chain.
contract PolicyRegistry {
    struct Envelope {
        uint8   dial;            // 1..10
        uint256 perTxCap;        // wei
        uint256 dailyCap;        // wei
        uint256 quorumAbove;     // wei — above this, N-of-M required
        uint256 humanGateAbove;  // wei — above this, a human must sign
        uint32  cooldownSec;
        uint16  drawdownBps;     // halt threshold, basis points
        bool    active;
    }

    mapping(address => Envelope) public envelopeOf;   // agent => envelope
    mapping(address => uint256)  public spentToday;
    mapping(address => uint256)  public dayStart;

    event EnvelopeSet(address indexed agent, uint8 dial);
    event DecisionAnchored(address indexed agent, bytes32 indexed intentId, uint8 verdict, uint256 value);
    event Halted(address indexed agent, string reason);

    /// @dev SAME integer math as services/envelope.py. Change one, change both.
    function deriveEnvelope(uint8 dial) public pure returns (Envelope memory e) {
        require(dial >= 1 && dial <= 10, "dial");
        e.dial           = dial;
        e.perTxCap       = uint256(dial) * uint256(dial) * 500 ether / 100;
        e.dailyCap       = e.perTxCap * 4;
        e.quorumAbove    = e.perTxCap / 2;
        e.humanGateAbove = e.perTxCap * 2;
        e.cooldownSec    = uint32(60 / dial);
        e.drawdownBps    = 500;
        e.active         = dial > 2;      // dial 1-2 is Observe: screen, never execute
    }

    function setDial(address agent, uint8 dial) external onlyOwner {
        envelopeOf[agent] = deriveEnvelope(dial);
        emit EnvelopeSet(agent, dial);
    }

    /// @notice Anchors a verdict. Called after the off-chain decision, before execution.
    /// 0=ALLOW 1=DENY 2=ESCALATE 3=EXPIRE
    function anchor(address agent, bytes32 intentId, uint8 verdict, uint256 value) external onlyGovernor {
        if (verdict == 0) {
            if (block.timestamp > dayStart[agent] + 1 days) {
                dayStart[agent] = block.timestamp;
                spentToday[agent] = 0;
            }
            Envelope memory e = envelopeOf[agent];
            require(e.active,                          "inactive");
            require(value <= e.perTxCap,               "perTxCap");
            require(spentToday[agent] + value <= e.dailyCap, "dailyCap");
            spentToday[agent] += value;
        }
        emit DecisionAnchored(agent, intentId, verdict, value);
    }
}
```

**Keep it this small.** Every extra function is Solidity you have to test in a 10-day window. The
contract exists to prove the envelope is enforceable independently of your backend — not to be a
complete system.

`deriveEnvelope` must be mirrored **exactly** in `services/envelope.py`, with a test asserting the
two produce identical values across all ten dial settings. That test is a demo beat in itself.

---

## 10. Repo tree

```
seb-cheneb/
├── README.md                        # setup — judges read this
├── docker-compose.yml               # api · redis · postgres · anvil
├── .env.example
│
├── engine/                          # ◄ ERAYA backend
│   ├── main.py
│   ├── models.py                    # Agent · Intent · Decision · Escalation · Execution
│   ├── mcp_server.py                # ★ the 6 tools + 1 resource (§8)
│   ├── routes/
│   │   ├── intents.py
│   │   ├── escalations.py
│   │   ├── decisions.py
│   │   ├── stream.py                # SSE live decision feed
│   │   └── reconcile.py             # ★ KeeperHub audit trail webhook / poll
│   └── services/
│       ├── admit.py                 # ◄ ERAYA HMAC A2A identity
│       ├── envelope.py              # ◄ ERAYA risk dial → envelope. MIRRORS THE CONTRACT
│       ├── screen.py                # ◄ ERAYA PolicyAuditor + InjectionSentinel
│       ├── simulate.py              # ★ calldata decode + simulation
│       ├── escalate.py              # ◄ ERAYA swarm quorum + human gate
│       ├── ledger.py                # ◄ ERAYA AuditSigner — signed decision records
│       ├── keeperhub.py             # ★ execution client (MCP or CLI)
│       ├── reconcile.py             # ★ audit trail ↔ decision log, alarms on mismatch
│       └── anchor.py                # ★ PolicyRegistry writes
│
├── contracts/
│   ├── src/PolicyRegistry.sol       # ★ port of Odra TradePolicy
│   ├── src/AgentRegistry.sol        # ★ port of Odra AgentRegistry
│   └── test/EnvelopeParity.t.sol    # ★ asserts chain math == engine math, all 10 dials
│
├── console/                         # ◄ ERAYA Next.js console
│   ├── app/
│   │   ├── feed/                    # live decisions (SSE)
│   │   ├── graph/                   # ◄ react-flow — intent → decision → execution
│   │   ├── escalations/             # pending approvals
│   │   ├── reconcile/               # ★ matched vs unmatched executions
│   │   └── policy/                  # the dial
│   └── package.json
│
├── agent/                           # ◄ Nemesis
│   ├── demo_agent.py                # proposes good intents
│   └── rogue_scenarios.py           # ★ the four failures from §1, on demand
│
├── scripts/
│   ├── first_transaction.py         # ★ DAY 1 — proves the hard gate
│   ├── seed_demo.py                 # ◄ Giani safe-demo pattern
│   └── replay_attack.py             # forged-signature demo prop
│
└── docs/
    ├── ARCHITECTURE.md
    └── QUICKSTART.md                # ★ feeds the §17 bounty PR
```

★ new · ◄ lifted from a prior repo

---

## 11. Core code shapes

### 11.1 The decision pipeline

```python
# engine/services/pipeline.py
async def decide(raw_intent: dict) -> Decision:
    # 1 ADMIT — the agent's identity, not its argument            ◄ ERAYA
    agent = admit.verify(raw_intent)          # HMAC sig, nonce, replay window
    if not agent:
        return Decision.deny(None, "identity_rejected")

    intent = Intent.parse(raw_intent, agent)

    # 2 ENVELOPE — deterministic bounds. Mirrors PolicyRegistry.deriveEnvelope
    env = envelope.derive(agent.dial)
    breach = envelope.check(intent, env, spent_today(agent))
    if breach:
        return ledger.record(Decision.deny(intent, breach))        # §4.3 never silent

    # 3 SCREEN — simulate first, then treat the rationale as hostile
    sim = await simulate.run(intent)                               # ★ new
    if not sim.ok:
        return ledger.record(Decision.deny(intent, f"simulation:{sim.reason}"))

    risk = screen.assess(intent, sim, agent.baseline)              # ◄ ERAYA PolicyAuditor
    if screen.injection_suspected(intent.rationale):               # ◄ ERAYA InjectionSentinel
        return ledger.record(Decision.escalate(intent, "rationale_suspect"))

    # 4 ESCALATE — value and anomaly both trigger it
    if intent.value > env.human_gate_above:
        return ledger.record(await escalate.human(intent, ttl=600))
    if intent.value > env.quorum_above or risk.anomalous:
        vote = await escalate.quorum(intent, n=2, m=3)             # ◄ ERAYA swarm quorum
        if not vote.passed:
            return ledger.record(Decision.deny(intent, f"quorum:{vote.tally}"))

    # 5 RECORD then anchor, then execute. Never the other way round.
    decision = ledger.record(Decision.allow(intent))               # ◄ ERAYA AuditSigner
    await anchor.write(agent.address, intent.id, ALLOW, intent.value)
    execution = await keeperhub.execute(intent)                    # ★ §11.2
    return decision.with_execution(execution)
```

Order matters: **record → anchor → execute.** If execution fails you have a recorded ALLOW with no
transaction, which is benign and visible. The reverse — executing before recording — produces a
transaction with no decision, which is exactly the alarm condition in §4.6.

### 11.2 KeeperHub client

```python
# engine/services/keeperhub.py
# ⚠️ SHAPE ONLY — confirm against docs.keeperhub.com/ai-tools/mcp-server first.

class KeeperHubClient:
    async def execute(self, intent: Intent) -> Execution:
        """Every approved intent leaves through here. There is no other path."""
        res = await self._call("execute_transaction", {
            "chain":     intent.chain,
            "to":        intent.target,
            "data":      intent.calldata,
            "value":     str(intent.value),
            "private":   True,               # MEV protection via non-public routing
            "gas_policy": "adaptive",        # congestion-aware with exponential backoff
            "sponsor":   intent.sponsored,   # mainnet Ethereum gas sponsorship
            "reference": intent.id,          # ★ carry our ID into their audit trail
        })
        return Execution.from_keeperhub(res)

    async def audit_trail(self, since: datetime) -> list[AuditEntry]:
        """trigger · simulation result · submitted transaction · gas used · outcome · timestamp"""
        return await self._call("get_audit_trail", {"since": since.isoformat()})
```

**Put `intent.id` in the `reference` field.** That single line is what makes reconciliation possible
— without it you are matching on timestamps and amounts, which is guesswork.

### 11.3 Reconciliation — the closing move

```python
# engine/services/reconcile.py
async def sweep(since: datetime) -> ReconcileReport:
    executed = await keeperhub.audit_trail(since)
    allowed  = {d.intent_id: d for d in ledger.decisions(since, verdict=ALLOW)}

    matched, orphans, ghosts = [], [], []

    for entry in executed:
        d = allowed.pop(entry.reference, None)
        if d is None:
            orphans.append(entry)            # 🚨 executed with no ALLOW — §4.6 alarm
        elif entry.value_wei != d.intent.value:
            orphans.append(entry)            # 🚨 executed, but not what we approved
        else:
            matched.append((d, entry))

    ghosts = list(allowed.values())          # approved, never executed — benign, but explain it

    if orphans:
        alarm.raise_(orphans)                # halt the agent, page the operator
    return ReconcileReport(matched, orphans, ghosts)
```

Run this on a timer and on every KeeperHub webhook. `orphans` should always be empty — and the demo
is showing that it is, then forcing one and watching the alarm fire.

---

## 12. Data model

```
Agent       address · name · dial · baseline_json · pubkey · active · created_at
Intent      id · agent_id · chain · target · method · calldata · value
            rationale · nonce · signature · received_at
Decision    intent_id · verdict(ALLOW|DENY|ESCALATE|EXPIRE) · reason · clause
            risk_json · signature · anchored_tx · decided_at
Escalation  id · intent_id · kind(QUORUM|HUMAN) · required · received
            ttl_expires_at · resolved_at · resolution
Execution   intent_id · keeperhub_ref · tx_hash · gas_used · outcome · executed_at
Reconcile   swept_at · matched · orphans · ghosts · alarm_raised
```

---

## 13. Build phases — 10 days, ~34 h new work

Build phase runs to 13 Aug. Your clean window is **4–13 Aug** (KSHAMA closes 2 Aug, WIMP 3 Aug).

| Phase | New hrs | Deliverable | Done when |
|---|---|---|---|
| **P0 — the gate** | 4 | Read both KeeperHub doc pages. Join the builder channel, ask the mainnet-vs-testnet question. `scripts/first_transaction.py` executes a trivial transaction through KeeperHub. Fork ERAYA, strip to the guardian core. | **You have a transaction link.** Nothing else matters until this exists |
| **P1 — the pipeline** | 8 | ADMIT → ENVELOPE → SCREEN → RECORD wired end to end. Envelope ported from ERAYA's dial. Allow and deny both produce signed records. | An intent proposed over HTTP is allowed, executed via KeeperHub, and recorded |
| **P2 — MCP** | 5 | The 6 tools + 1 resource. Nemesis proposes intents through MCP instead of HTTP. | An unmodified agent framework can drive it |
| **P3 — contracts** | 7 | `PolicyRegistry.sol` + `AgentRegistry.sol` deployed. `EnvelopeParity.t.sol` passing across all 10 dials. Anchoring wired. | Chain and engine agree, provably |
| **P4 — escalation + reconcile** | 6 | Quorum + human gate + TTL expiry. Reconciliation sweep with orphan alarms. | You can force an orphan and watch the alarm fire |
| **P5 — surface + ship** | 4 | Console: live feed, react-flow decision graph, escalations, reconcile view. Demo video. Bounty PR. Submit. | Submitted 12 Aug |

### Day map

| Days | Phase | Checkpoint |
|---|---|---|
| **4–5 Aug** | P0 | Transaction link exists and is pasted somewhere safe |
| **6–7 Aug** | P1 | Allow + deny both work end to end |
| **8 Aug** | P2 | MCP surface live |
| **9–10 Aug** | P3 | Contracts deployed, parity test green |
| **11 Aug** | P4 | Orphan alarm demoed |
| **12 Aug** | P5 | **Submit** — a full day before the deadline |

### Cut list — in order

1. `AgentRegistry.sol` (keep `PolicyRegistry` — it's the interesting one)
2. react-flow decision graph → a plain table
3. Anomaly baseline → static thresholds only
4. Swarm quorum → human gate only
5. x402 metering (the BRAINWAVE layer)
6. Onchain anchoring entirely → off-chain policy + reconciliation only

**Never cut:** the transaction link · the KeeperHub execution path · signed decision records ·
reconciliation with orphan alarms. Those four are the submission.

---

## 14. Demo video

They asked for a short video showing your agent executing onchain through KeeperHub. Lead with the
transaction; the governance story lands harder once they've seen something real happen.

| Time | Shot | Say |
|---|---|---|
| 0:00–0:20 | Nemesis proposes a normal intent → console shows ALLOW → **tx hash on a block explorer** | "This is a real transaction, executed through KeeperHub, approved by a policy layer the agent doesn't control." |
| 0:20–0:45 | Same agent proposes an unlimited-approval intent → **DENY**, with the clause that caught it | "The agent's reasoning was coherent. It was still outside the envelope. And the denial is a record — the operator can see exactly what stopped it and who could have overridden it." |
| 0:45–1:15 | Rogue scenario: poisoned rationale argues for a treasury transfer → **ESCALATE** → human gate → reject | "This is the failure execution reliability can't help with. The transaction was valid. It would have landed." |
| 1:15–1:45 | Dial to 9 → same intent now ALLOWs → dial back → show `EnvelopeParity` test green | "One dial derives the whole envelope. And the contract recomputes it onchain with the same integer math — chain and engine cannot disagree." |
| 1:45–2:15 | **Force an orphan.** Reconciliation sweep → 🚨 alarm → agent halted | "Every transaction KeeperHub executed, matched against every decision we made. An execution with no matching approval is an alarm, not a log line." |
| 2:15–2:30 | `check_envelope` from a plain MCP client | "Any agent framework. Six tools. It can ask permission before it commits to a plan." |
| 2:30–2:45 | Dial 1 — Observe mode | "This is how a team adopts it: shadow mode for a week, screening everything, approving nothing." |

**Stage first:** the day-1 transaction pre-executed and open in a block-explorer tab · `rogue_scenarios.py`
on a hotkey · seeded decision history so the feed isn't empty · a second human-approver session
already logged in.

---

## 15. The bounty — take it, it stacks

$1,000 split between two winners for **Best Onboarding UX Improvement**: whatever most improves the
new-builder experience, getting someone from zero to first executed transaction faster. Awarded as a
**merged PR**, judged separately, and stackable with the Grand Prize.

You are unusually well placed for this, because on day 1 you will personally do the zero-to-first-
transaction journey with fresh eyes. **Keep a friction log while you do it** — every step that
confused you, every missing default, every error message that didn't say what to fix.

| Do | Effort |
|---|---|
| Friction log during P0, verbatim | 0 h — you're doing it anyway |
| Open an issue with the top 3 frictions, concretely | 1 h |
| PR: a quickstart that takes a new builder to a live transaction in one command | 3 h |
| PR: the missing example your log says was missing | 2 h |

~6 hours for an independent shot at $500–1,000, using work you'd generate as a by-product. The
highest ratio on the board.

Open the issue **early in the build phase**, not on day 9 — maintainers merge things they've had
time to discuss.

---

## 16. Submission checklist

### Hard requirements

- [ ] **A link to a real transaction executed via KeeperHub** ← the gate. Confirm mainnet vs testnet in the builder channel on day 1
- [ ] Short demo video showing the agent executing onchain through KeeperHub
- [ ] KeeperHub is the onchain execution layer — no bypass path anywhere in the code
- [ ] Working, runnable build. Public repo, setup instructions, live URL or one-command local run
- [ ] Submitted on DoraHacks before **13 Aug, 12:00 UTC+2** — aim for 12 Aug

### Score-moving

- [ ] Bounty PR opened and ideally merged (§15)
- [ ] Prior-work disclosure (§6.8)
- [ ] `EnvelopeParity` test in the README — chain math == engine math, all 10 dials
- [ ] Reconciliation orphan alarm shown in the video
- [ ] MCP surface documented so another team could point their agent at it
- [ ] Appeared in the builder channel during office hours — judges are the KeeperHub engineers
- [ ] **No keys in the repo.** Check `git log -p`, not just the working tree. This project holds wallet credentials

### Environment

```bash
KEEPERHUB_API_KEY=      KEEPERHUB_ENDPOINT=     KEEPERHUB_MCP_URL=
CHAIN_RPC_URL=          CHAIN_ID=               GOVERNOR_PRIVATE_KEY=
POLICY_REGISTRY_ADDR=   AGENT_REGISTRY_ADDR=
AGENT_HMAC_SECRET=      APPROVER_PUBKEYS=
ANTHROPIC_API_KEY=      GROQ_API_KEY=
DATABASE_URL=           REDIS_URL=
```

---

## 17. Risk register

| Risk | Likelihood | Mitigation |
|---|---|---|
| **No transaction link by the deadline** | **Fatal if it happens** | P0 exists solely to remove this risk on day 1. Do nothing else until the link exists |
| Mainnet required and gas/funds bite | High | Ask in the builder channel day 1. They sponsor mainnet gas — find out exactly what that covers |
| KeeperHub MCP surface differs from §11.2 | High | Read the docs before writing the client. Ask in office hours |
| Casper/Odra → Solidity port overruns | Medium | Contract is deliberately ~80 lines. If it slips past 10 Aug, take cut #6 — off-chain policy plus reconciliation still makes a strong submission |
| Three concurrent blockchain entries | **High** | §18 |
| Judging weights unknown | Medium | Read the criteria section and re-weight §13 |
| Demo has no real failure to show | Medium | `rogue_scenarios.py` is a deliverable, not a nice-to-have. Build it in P4 |
| Key leak — this repo holds wallet credentials | Medium | `.env` only, `git-secrets` pre-commit hook, and a throwaway governor key for the demo |

---

## 18. Portfolio reality

You now have **three** blockchain hackathon entries in flight:

| Project | Event | Status |
|---|---|---|
| **ORISIS** | iExec WTF Summer Edition | confidential batch execution on Nox |
| **ERAYA × BRAINWAVE** | x402 Blockchain Track | paid-MCP middleware |
| **SEB-CHENEB** | KeeperHub Agents Onchain — **13 Aug** | this |

Plus KSHAMA (2 Aug), WIMP (3 Aug), IBPS SO Prelims (29 Aug), Virtual Cell Challenge (20 Aug) and
Epic MegaGrants (4 Sept).

**Two of those three blockchain entries share a spine.** BRAINWAVE is paid-MCP middleware;
SEB-CHENEB is a policy layer exposed over MCP that KeeperHub can meter via x402. Building them as
one core with two framings is not a compromise — it is a better use of the same 34 hours, and both
submissions get a more complete system.

ORISIS is the one to leave alone or drop. Its TEE batch-netting shares nothing with the other two,
and three unrelated blockchain builds across August is how all three end up at 70%.

**The honest ranking, if something has to give:** KSHAMA > SEB-CHENEB > WIMP > ORISIS. SEB-CHENEB
ranks above WIMP because it has a 10-day clean window, ~70% reuse, and a stackable bounty — not
because the idea is better.

---

## 19. First commands

```bash
# 1 — the gate. Nothing else matters until this returns a tx hash.
open https://docs.keeperhub.com/ai-tools/mcp-server
open https://docs.keeperhub.com/ai-tools/agentic-wallet
# join the builder channel → ask: "does a testnet tx satisfy the submission requirement,
# or must it be mainnet? what does gas sponsorship cover?"

# 2 — fork the spine
git clone <your-eraya-repo> seb-cheneb && cd seb-cheneb && rm -rf .git && git init
# keep: guardian/ · mcp_server · risk dial · quorum · A2A identity · console
# delete: casper/ · quant desk · trading · x402 paywall (for now)

# 3 — contracts
curl -L https://foundry.paradigm.xyz | bash && foundryup
forge init contracts && cd contracts

# 4 — prove the gate
python scripts/first_transaction.py     # ← paste the tx hash into README.md immediately

# 5 — start the friction log (this is the §15 bounty)
touch docs/FRICTION_LOG.md
```

---

## 20. The one-paragraph pitch

> Agent hackathons reward reasoning; KeeperHub solves the last mile between a decision and a
> transaction that lands. SEB-CHENEB fills the gap between them — the governor that decides whether
> the transaction should have been submitted at all. Any agent framework proposes an intent over
> MCP; SEB-CHENEB verifies the agent's identity rather than trusting its argument, bounds the action
> inside a policy envelope derived from a single risk dial, simulates it, screens the stated
> rationale for injection, escalates high-stakes actions to swarm quorum or a human, and records
> every verdict — allow, deny, escalate, expire — as a signed record. Approved intents execute
> through KeeperHub. The envelope is recomputed onchain with the same integer math as the engine, so
> the two cannot disagree. And every transaction KeeperHub executes is reconciled back against the
> decision log: an execution with no matching approval is an alarm, not a log line. Agents propose.
> SEB-CHENEB commits.

---

*SEB-CHENEB · build spec · 31 July 2026*
