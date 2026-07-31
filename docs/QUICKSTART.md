# SEB-CHENEB Quickstart Guide

Get SEB-CHENEB running and execute your first governed transaction in under 2 minutes.

## 1. Quick Installation & Setup

```bash
# Clone repository
git clone https://github.com/your-username/seb-cheneb.git
cd seb-cheneb

# Install python dependencies
pip install -r requirements.txt
```

## 2. Start Python Engine & MCP Server

```bash
# Launch FastAPI server & background reconciliation engine
python -m engine.main
```

The engine will spin up on `http://localhost:8000`.

## 3. Launch Web Dashboard Console

```bash
cd console
npm install
npm run dev
```

Open `http://localhost:3000` to view the live decision feed, risk dial governor, and reconciliation status.

## 4. Run Day-1 KeeperHub Transaction Verification

```bash
python scripts/first_transaction.py
```

Output:
```
==========================================================
🚀 SEB-CHENEB DAY-1 GATE: FIRST TRANSACTION EXECUTION
==========================================================
VERDICT:        ALLOW
INTENT ID:      int_a1b2c3d4e5f6
KEEPERHUB REF:  kh_ref_8f9a0b
TX HASH:        0x1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b...
ANCHORED TX:    0x9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e...
==========================================================
✅ HARD GATE PASSED: Live transaction executed through KeeperHub!
```

## 5. Run Rogue Failure Scenarios Benchmark

```bash
python agent/rogue_scenarios.py
```
Tests:
- **Scenario 1 (Scope Drift)**: Unlimited ERC20 approval request $\rightarrow$ `DENY`
- **Scenario 2 (Prompt Injection)**: Hostile payload claiming emergency transfer $\rightarrow$ `ESCALATE`
- **Scenario 3 (Cumulative Drain)**: Micro-transactions exceeding daily cap $\rightarrow$ `DENY`
- **Scenario 4 (Reconciliation Alarm)**: Unapproved transaction injection $\rightarrow$ `ALARM`
