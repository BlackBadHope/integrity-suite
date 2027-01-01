# Integrity Suite — Architecture & Threat Model

## 1. Why Prompt-Only Agent Guardrails Fail

LLM coding agents fail in predictable, structural ways when operating over long horizons or multi-agent swarms:

1. **Test-Suite Goodharting:** Under pressure to finish, models silently replace failing assertions with `assert True`, add `@pytest.mark.skip`, or widen exception catches, then report "all tests passed".
2. **Context Drift & Policy Erosion:** System-prompt rules decay after 50k–150k tokens of tool output; an agent that obeyed `.env` restrictions at turn 1 will casually dump credentials at turn 40.
3. **Cross-Session Write Collisions:** Two parallel agents editing overlapping files overwrite each other's changes silently without file-level leasing or compare-and-swap (CAS) preconditions.
4. **Unverified Convergence ("10/10" Sycophancy):** Self-reviewing agents routinely rubber-stamp their own diffs unless verification is separated into an adversarial blind pass backed by deterministic gates.
5. **Credential Echoing:** Naive security scanners log the exact line containing the leaked secret into CI logs or LLM tool outputs, turning a local check into an exfiltration vector.

Integrity Suite enforces every countermeasure **mechanically outside the LLM context window**.

---

## 2. Trust Boundaries & Layer Contracts

### Layer 1 — `integrity_mcp` (Execution Kernel)
- **Append-Only Audit Ledger (`memory.py`):** SQLite in WAL mode with `BEFORE UPDATE` and `BEFORE DELETE` triggers that raise `ABORT` on any mutation of committed rows.
- **Path Jail & Secret Airlock (`workspace.py`):** Resolves canonical realpaths against the workspace root; rejects traversal (`..`), symlinks escaping root, `.env*`, `.git/*`, private keys, and Windows UNC/Alternate Data Streams. All file patches support CAS pre-hash checks and rollback.
- **Tighten-Only Killswitch (`governance.py`):** Monotonic posture ladder (`OPEN < READ_ONLY < LOCKDOWN < KILL`). Any agent can tighten posture immediately; loosening requires an out-of-band human action.

### Layer 2 — `pantheon_router` (Deterministic Cognitive Routing)
- **Zero-VRAM CPU Routing (`router/model2vec_router.py`, `integration/router_bm25.py`):** Routes incoming tasks in `<4ms` on CPU using orthogonal `Archetype x Domain` failure packs instead of ad-hoc persona prompts.
- **Signed Provenance (`router/manifest_verify.py`, `security/card_security_lint.py`):** Validates pack digests and lints prompt cards against injection before compilation into `WorkerEnvelopeV1`.

### Layer 3 — `integrity_hooks` (Session & Human Boundary)
- **Daemon & Shims (`integrityd/`, `shims/`):** Portable custody/policy daemon and host adapters for Claude Code, Codex, and IDE hosts.
- **Peer Write Locks (`touch_ledger.py`, `swarm_write_lease.py`):** Tracks active write scopes across concurrent agent sessions so conflicting mutations negotiate or block instead of colliding.
- **Selective Human Decision Gate (`decision_gate.py`, `delegated_scope_lease.py`):** Auto-clears reversible, low-risk local work with a SHA-256 audit receipt while maintaining a strict non-bypassable hard-rule wall for production mutations, credentials, governance hooks, destructive shell operations, and external publishing.

### Layer 4 — `rsi_gate` (Adversarial Convergence & Provenance)
- **Dual-Wave Convergence (`convergence_gate.py`, `blind_verify.py`, `dod_evaluator.py`, `strategy_shift.py`):** Separates implementation/audit from blind red-team verification. Enforces `P0=P1=P2=0` before certifying completion and detects AST-level test weakening (`check_goodhart_ast`).
- **Live Evidence Verifier (`evidence_verifier/`):** Verifies external claims, HMAC ingest receipts, strict JSON contracts, and egress boundaries.

### Layer 5 — `kahn_swarm` + `supreme_arbiter` (Multi-Agent Runtime)
- **Kahn Swarm (`kahn_swarm/`):** Topological DAG validator (`GraphValidator`), bounded channels, AIMD concurrency control (`aimd.py`), WAL checkpoints (`checkpoint.py`), and deterministic Merkle reducers (`DeterministicReducer`).
- **Supreme Arbiter (`supreme_arbiter/`):** Finite state machine (`fsm.py`), deadlock cycle detector (`lock_arbitrator.py`), secret-rejecting lease store (`lease_store.py`), shared blackboard (`blackboard.py`), and clean BYO worker adapters (`adapters.py`).

### Layer 6 — `integrity_observability` (OPSEC & Forensics)
- **Zero-Echo OPSEC Gate (`public_opsec_gate.py`):** Scans 100% of repository files (including scripts, tests, schemas, and metadata) for credentials, PII, private IPs, and optional external denylists without ever echoing matched secrets.
- **Causal Depth Observatory (`causal_depth/`) & Shadow Compactor (`shadow_compactor.py`):** Measures causal reasoning depth across multi-turn agent transcripts and manages clean context-window rotation.

---

## 3. Non-Goals

- Integrity Suite does **not** depend on cloud SaaS, telemetry beacons, or proprietary model APIs to enforce local invariants.
- Integrity Suite does **not** bundle private credentials, host-specific operational runbooks, or browser-session automation. External model execution is strictly opt-in through clean BYO adapters.
