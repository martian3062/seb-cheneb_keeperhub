# SEB-CHENEB Onboarding UX Friction Log

**Bounty Entry: Best Onboarding UX Improvement**

This log documents onboarding friction points encountered during zero-to-first transaction integration.

---

### Friction Point 1: Unclear MCP Tool Input Signature Formats
- **Issue**: Standard agent frameworks expect MCP tools to return plain JSON string descriptions rather than raw dictionary objects.
- **Resolution**: `mcp_server.py` serializes all tool responses with `json.dumps(..., indent=2)` and exposes concise parameter schemas.

---

### Friction Point 2: Silent Failures vs Explicit Denial Records
- **Issue**: When an agent transaction is denied, standard execution nodes drop the request silently, leading to hanging loops.
- **Resolution**: SEB-CHENEB stores signed DENY decision records containing the exact triggering clause (`clause:per_tx_cap_exceeded`), allowing agents to self-correct.

---

### Friction Point 3: Execution Reference Disconnect
- **Issue**: Matching onchain transaction hashes against agent intent IDs based on timestamp heuristic is fragile.
- **Resolution**: Instructed the execution payload to pass `intent.id` directly into KeeperHub's `reference` field, enabling 100% deterministic audit trail reconciliation.
