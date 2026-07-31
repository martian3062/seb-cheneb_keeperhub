import time
import uuid
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class Verdict(str, Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    ESCALATE = "ESCALATE"
    EXPIRE = "EXPIRE"

class EscalationKind(str, Enum):
    QUORUM = "QUORUM"
    HUMAN = "HUMAN"

class Envelope(BaseModel):
    dial: int = Field(ge=1, le=10)
    per_tx_cap_wei: int
    daily_cap_wei: int
    quorum_above_wei: int
    human_gate_above_wei: int
    cooldown_sec: int
    drawdown_bps: int = 500
    active: bool

class Agent(BaseModel):
    id: str
    address: str
    name: str
    dial: int = 5
    pubkey: str = ""
    baseline_max_value_wei: int = 100 * 10**18
    active: bool = True
    created_at: float = Field(default_factory=time.time)

class Intent(BaseModel):
    id: str = Field(default_factory=lambda: f"int_{uuid.uuid4().hex[:12]}")
    agent_id: str
    agent_address: str
    chain: str = "ethereum"
    target: str
    method: str
    calldata: str = "0x"
    value_wei: int = 0
    rationale: str
    nonce: int
    signature: str
    sponsored: bool = True
    received_at: float = Field(default_factory=time.time)

class Decision(BaseModel):
    intent_id: str
    agent_id: str
    verdict: Verdict
    reason: str
    clause: Optional[str] = None
    risk_score: float = 0.0
    risk_details: Dict[str, Any] = Field(default_factory=dict)
    signature: str = ""
    anchored_tx: Optional[str] = None
    escalation_id: Optional[str] = None
    execution_ref: Optional[str] = None
    tx_hash: Optional[str] = None
    decided_at: float = Field(default_factory=time.time)

class Escalation(BaseModel):
    id: str = Field(default_factory=lambda: f"esc_{uuid.uuid4().hex[:12]}")
    intent_id: str
    kind: EscalationKind
    required_votes: int = 1
    received_votes: int = 0
    approvers: List[str] = Field(default_factory=list)
    status: str = "PENDING"  # PENDING, APPROVED, REJECTED, EXPIRED
    ttl_expires_at: float
    resolved_at: Optional[float] = None
    resolution_note: Optional[str] = None

class Execution(BaseModel):
    intent_id: str
    keeperhub_ref: str
    tx_hash: str
    gas_used: int = 21000
    outcome: str = "SUCCESS"  # SUCCESS, FAILED, PENDING
    executed_at: float = Field(default_factory=time.time)

class AuditEntry(BaseModel):
    reference: str  # intent_id
    tx_hash: str
    target: str
    value_wei: int
    gas_used: int
    status: str
    timestamp: float

class ReconcileReport(BaseModel):
    swept_at: float = Field(default_factory=time.time)
    matched_count: int = 0
    orphan_count: int = 0
    ghost_count: int = 0
    matched: List[Dict[str, Any]] = Field(default_factory=list)
    orphans: List[Dict[str, Any]] = Field(default_factory=list)
    ghosts: List[Dict[str, Any]] = Field(default_factory=list)
    alarm_raised: bool = False
