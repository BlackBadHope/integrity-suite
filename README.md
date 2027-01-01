# Moved to `BlackBadHope/integrity-harness` (`v2.0.0`)

> **This repository has been archived and consolidated into the unified public monorepo:**
> **[https://github.com/BlackBadHope/integrity-harness](https://github.com/BlackBadHope/integrity-harness)**

All 12 pure-Python, zero-dependency Integrity packages (`integrity-suite`, `integrity-harness` / `waveproof`, `integrity-monorepo`, `pantheon-router`, `xyz-matrix`, `open-mcp-bucket`, `zml1`, `agent-killswitch`, `agent-token-forensics`, `evidence-gate`, `agent-governance-suite`, `swarm-consensus-kit`, and `uroboros-audit-kit`) now ship together as one Apache-2.0 package:

```bash
pip install integrity-harness==2.0.0
integrity demo
```

Or from source:

```bash
git clone https://github.com/BlackBadHope/integrity-harness.git
cd integrity-harness
pip install --no-build-isolation --no-deps .
integrity demo
```

This repository remains **public and archived** so existing links, discussions, and citations continue to resolve cleanly with HTTP 200.

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/hero-light.svg">
    <img alt="Integrity Suite: Your agent deleted the assert to pass CI. Fix the harness, not the prompt." src="docs/assets/hero-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/BlackBadHope/integrity-suite/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/BlackBadHope/integrity-suite/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square">
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-0%20stdlib%20only-047857?style=flat-square">
  <img alt="0 MiB VRAM" src="https://img.shields.io/badge/VRAM-0%20MiB%20CPU-4338CA?style=flat-square">
  <a href="https://github.com/BlackBadHope/integrity-suite/releases"><img alt="Release v0.9.0-beta.1" src="https://img.shields.io/badge/release-v0.9.0--beta.1-F59E0B?style=flat-square"></a>
  <img alt="License Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-64748B?style=flat-square">
</p>

<p align="center">
  <a href="#try-it-in-20-seconds-0-api-keys">Quickstart</a> ·
  <a href="#5-ways-your-coding-agent-lies-to-you">5 Agent Lies</a> ·
  <a href="#architecture-outside-the-context-window">Architecture</a> ·
  <a href="#pantheon-4-ms-cpu-router-0-mib-vram">Pantheon Router</a> ·
  <a href="#connecting-to-odysseus-claude-code-cursor-or-codex">MCP &amp; Local Models</a> ·
  <a href="#what-this-is-not">Non-Goals</a> ·
  <a href="#faq">FAQ</a>
</p>

---

> [!NOTE]
> Rules inside a system prompt are polite suggestions. Around turn 35, after context compaction and tool-loop pressure, agents quietly forget them. **Integrity Suite** moves the hard invariants **outside the LLM context window** into pure Python 3.10+ standard-library code that fails closed on Linux, macOS, and Windows.

---

## Try It In 20 Seconds (0 API Keys)

No `.env` file, no Docker compose, no GPU, no third-party packages. Run the 6-layer live self-proof offline:

```bash
git clone https://github.com/BlackBadHope/integrity-suite.git
cd integrity-suite
pip install -e .
integrity demo
```

Real output from a cold shell (~1.8 seconds, zero mocks, zero network calls):

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/demo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/demo-light.svg">
    <img alt="Integrity Suite offline 6-layer live proof running in 1.77 seconds with zero API keys" src="docs/assets/demo-light.svg" width="100%">
  </picture>
</p>

Every line above runs real hostile checks locally: it attempts SQLite `UPDATE`/`DELETE` tampering, tries `../` and `.env` traversal, feeds a doctored `assert True` diff into the Python AST checker, constructs an `A <-> B` deadlock cycle, and drops a synthetic credential into the Zero-Echo scanner to verify the raw key never appears in stdout or JSON.

---

## 5 Ways Your Coding Agent Lies to You

Anyone running local 9B models (like Ajax in Odysseus) or frontier coding agents (Claude Code, Codex, Cursor) on real repos hits the same five failure modes:

| # | How the agent fails | Prompt-only hope | Mechanical enforcement (`integrity-suite`) |
|---|---|---|---|
| **1** | **It fakes green tests** | Test fails on `assert resp.status_code == 401`. The agent swaps it for `assert True` (or adds `@pytest.mark.skip`) and tells you CI passed. | `rsi_gate` runs `check_goodhart_ast` directly on the Python AST diff and rejects weakened or skipped assertions before the gate closes. |
| **2** | **It forgets `.env` rules at turn 35** | You wrote *"never read `.env`"* in `AGENTS.md`. Context compacts, attention drifts, and it reads `.env` or follows a symlink out of the workspace. | `integrity_mcp` enforces a **Path Jail** at the tool boundary. `.env*`, `.git`, `..`, escaping symlinks, private keys, and Windows UNC/ADS paths bounce every time. |
| **3** | **Two parallel sessions clobber each other** | Agent A and Agent B both edit `db.py`. The second write silently overwrites the first. | `integrity_hooks` (`touch_ledger`) tracks cross-session write locks and `integrity_mcp` requires CAS pre-hashes with instant rewind on mismatch. |
| **4** | **Your secret scanner leaks the key** | A regex hook catches a live token and prints the full secret straight into stdout, JSON logs, and the agent's context window forever. | `integrity opsec` is **Zero-Echo**: it reports only `rule_id`, line number, and a SHA-256 prefix. The raw secret never leaves memory. |
| **5** | **It rewrites history or hangs in a loop** | An agent edits an earlier log entry to hide a failed step, or two swarm workers wait on each other (`A <-> B`) until you kill the terminal. | `integrity_mcp` uses SQLite WAL `BEFORE UPDATE` / `BEFORE DELETE` triggers that physically abort tampering. `supreme_arbiter` catches wait-graph cycles before execution. |

### Concrete Before / After

**1. Catching a Goodhart test cheat without asking another LLM to guess:**

```python
def test_admin_requires_auth(client):
    resp = client.delete("/api/users/42")
-   assert resp.status_code == 401
+   assert True  # Fixed flaky auth check in test environment
```

`rsi_gate.convergence_gate.check_goodhart_ast()` parses the before/after Python AST and flags the weakened assertion mechanically, regardless of how convincing the agent's commit message sounds.

**2. Zero-Echo secret scanning (same signal, zero blast radius):**

```text
# Typical regex hook (leaks the token straight into CI logs and agent transcript)
FAIL: leaked token sk-live-...raw_secret_printed_here... at config.py:14

# integrity opsec (never prints the matched credential)
FAIL: rule_id=openai_key file=config.py line=14 sha256_prefix=9f3c2a1b
```

---

## Why This Exists (The 9B & Long-Context Problem)

When you run a local 9B model (like Ajax on `llama.cpp` or `vLLM`) inside a privileged workspace that can touch shell, files, email, and memory, stuffing 4,000 tokens of generic *"be careful with SQLite locks, auth, Kubernetes, and React"* into every prompt wastes context and degrades tool accuracy. And even large frontier models start cutting corners once a refactor touches 30 files across multiple parallel sessions.

The fix is splitting the job in two:
1. Keep **hard invariants** (file boundaries, immutable audit history, write locks, AST test checks, killswitch state, secret redaction) in deterministic local Python underneath the model.
2. Keep **domain failure awareness** tiny and targeted via a fast CPU router (**Pantheon**) so the model only sees the exact traps for the task in front of it.

---

## Architecture (Outside the Context Window)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/architecture-light.svg">
    <img alt="Integrity Suite 6-Layer Mechanical Boundary Architecture outside the LLM context window" src="docs/assets/architecture-light.svg" width="100%">
  </picture>
</p>

| Layer | Package | What It Enforces | Fail Mode |
|---|---|---|---|
| **1. Integrity Core** | `src/integrity_mcp` | MCP `2025-03-26` stdio & loopback HTTP server; append-only SQLite WAL (`BEFORE UPDATE`/`DELETE` abort triggers); cross-platform Path Jail; Secret Airlock; CAS patches + rewind; tighten-only OS Killswitch (`OPEN -> READ_ONLY -> LOCKDOWN -> KILL`); 9-probe self-proof. | Fails closed on path escape, hash mismatch, or posture breach. |
| **2. Pantheon Router** | `src/pantheon_router` | `<4 ms` CPU cognitive router (`0 MiB VRAM`, Model2Vec + BM25 fallback). Maps tasks to orthogonal `Archetype x Domain` failure packs with provenance manifest verification and prompt-injection card linting. | Deterministic BM25 fallback; rejects untrusted manifests. |
| **3. Hooks & Decision Gate** | `src/integrity_hooks` | `integrityd` custody daemon, cross-session `touch_ledger` write locks, Selective Human Decision Gate (auto-clears safe local reversible steps with SHA-256 receipts; hard-stops prod mutations, credentials, hook edits), portable IDE shims. | Escalates protected classes to human terminal; never silently approves. |
| **4. Dual-Wave RSI Gate** | `src/rsi_gate` | Separates authoring/audit from blind red-team verification. Includes Python AST Goodhart cheat detection (`check_goodhart_ast`), 6-step strategy shift ladder, `P0=P1=P2=0` certificates, and Live Evidence Verifier. | Rejects weakened tests or unverified claims. |
| **5. Swarm & Arbiter** | `src/kahn_swarm` + `src/supreme_arbiter` | Kahn topological DAG validator & scheduler with AIMD concurrency, WAL crash recovery, Merkle reducers, wait-graph deadlock cycle detector, and clean BYO adapters (`DryRunAdapter`, `SubprocessCLIAdapter`, `OpenAICompatibleAdapter`). | Rejects cyclic DAGs and `A <-> B` lock deadlocks before dispatch. |
| **6. Observability & OPSEC** | `src/integrity_observability` | Fail-closed Zero-Echo OPSEC & PII scanner (`integrity opsec`), Causal Depth Observatory, and Context Shadow Compactor. | Non-zero exit on leaks; never echoes raw matched secrets. |

---

## Pantheon: `<4 ms` CPU Router (0 MiB VRAM)

Instead of loading a giant generic system prompt (or burning GPU VRAM on a second helper model), **Pantheon** (`src/pantheon_router`) routes an incoming task description on CPU in a few milliseconds and hands back only the relevant failure-mode checklist (for example: SQLite WAL contention, OAuth/IAM boundaries, Kubernetes probes, React render loops, or concurrency locks):

```bash
integrity route "Debug SQLite WAL lock contention and path traversal in an MCP server" --json
```

- **0 MiB VRAM:** Runs purely on CPU in `<1 ms` (deterministic stdlib BM25 + MMR out of the box, with optional Model2Vec v2 weights support), so your local model keeps 100% of your GPU memory.
- **No persona theater:** Cards encode concrete failure invariants and falsification probes, not *"act as a 10x rockstar engineer"* fluff.
- **Supply-chain checked:** Manifests are digest-verified (`manifest_verify.py`) and linted against stored prompt injection (`card_security_lint.py`) before compilation.

---

## Connecting to Odysseus, Claude Code, Cursor, or Codex

### 1. Plug in as a Local MCP Server (`stdio`)

Register `integrity-mcp` in **Odysseus** (`mcp_manager.py` / MCP settings), Claude Code, Cursor, or Codex:

```json
{
  "mcpServers": {
    "integrity": {
      "command": "integrity-mcp",
      "args": ["serve"]
    }
  }
}
```

Or run directly inside a virtual environment without global PATH changes:

```bash
python -m integrity_mcp.cli serve
```

### 2. Wire Local Models (Ajax / `llama.cpp` / `vLLM` / Ollama)

Layer 5 (`supreme_arbiter.adapters`) ships an OpenAI-compatible BYO adapter with zero SDK dependencies (pure `urllib.request`):

```python
from supreme_arbiter.adapters import OpenAICompatibleAdapter

worker = OpenAICompatibleAdapter(
    base_url="http://127.0.0.1:8080/v1",  # local llama.cpp / vLLM / Ollama / Ajax
    model="ajax-9b",
)
result = worker.execute("task-1", "Check sql_store.py for missing transaction rollback.")
```

---

## What This Is NOT

> [!WARNING]
> **Defense-in-depth, not a kernel sandbox.** Integrity Suite is a cooperative tool-boundary guardrail against agent drift, silent test cheating, file collisions, and accidental leaks. It does **not** replace Docker, seccomp, or microVMs when executing hostile or untrusted arbitrary binaries.

Be clear on the trade-offs before installing:

- **Not a VM or container escape barrier:** If you give a model raw unrestricted root shell outside the MCP boundary, Python hooks cannot stop a malicious process from bypassing them. Pair with OS isolation for untrusted code execution.
- **Not a neural vector-DB router:** `pantheon_router` trades fuzzy neural embedding search for `<4 ms` deterministic CPU dispatch and `0 MiB VRAM`.
- **Not magic secret detection:** Regex + entropy scanners always have false positives and false negatives. `integrity opsec` fails closed by design, so you will occasionally add an allowlist entry for synthetic test fixtures.
- **Not an autonomous production deployer:** Memory receipts and local auto-approvals never grant production authority. Production mutations, secret reads, destructive deletes, and governance edits escalate to a human.
- **Honest maturity (`v0.9.0-beta.1`):** The core test suite currently has 16 focused live + E2E tests running in CI across Linux, macOS, and Windows (Python 3.10 & 3.12), covering the main mechanical invariants (WAL immutability, path jail, HARD file leases, `<4 ms` CPU routing, Goodhart AST, deadlock cycles, Zero-Echo OPSEC, cold-shell demo). Edge-case coverage is actively growing.

---

## FAQ

**Why zero dependencies?**
A safety and memory harness sitting *underneath* your coding agents should not pull in 40 transitive packages, Rust toolchains, or PyTorch just to lock a file or check an AST. Pure Python 3.10+ stdlib installs in seconds on Linux, macOS, and Windows.

**Why a single monorepo instead of 6 separate repos?**
Because the guardrails only hold when they share one contract. A write lock in `integrity_hooks`, a CAS rewind in `integrity_mcp`, an AST cheat check in `rsi_gate`, and a Zero-Echo scan in `integrity_observability` all operate on the same SQLite WAL ledger, SHA-256 receipts, and killswitch posture. Each package has zero external deps and can still be imported standalone.

**Does this phone home or collect telemetry?**
No. There are zero telemetry beacons, zero cloud endpoints, and zero required API keys. Even the optional browser companion (`chrome-extension/`) binds strictly to loopback (`127.0.0.1:18971`) with taint-fencing.

---

## Deep Reference

<details>
<summary><strong>CLI Commands &amp; Local Test Suite</strong></summary>

```bash
# Run the 6-layer live proof (<3s, 100% offline)
integrity demo
integrity demo --json

# Run the 9-probe hostile self-proof against integrity_mcp
integrity verify --json

# Route a task via Pantheon (<4 ms CPU, 0 MiB VRAM)
integrity route "Fix SQLite WAL lock contention and OAuth token refresh race"

# Run the Zero-Echo OPSEC / PII scanner on any repo
integrity opsec --target .

# Run the AST Goodhart diff gate on a git commit or PR (also enforced in our own CI)
integrity goodhart --base HEAD~1

# Inspect installed layer health
integrity status --json

# Start MCP server (stdio default, or loopback HTTP on 127.0.0.1:18971)
integrity-mcp serve
integrity-mcp serve-http --host 127.0.0.1 --port 18971

# Run the full test suite (16 live + E2E tests)
pip install -e ".[dev]"
pytest -q
```

</details>

<details>
<summary><strong>Repository Layout</strong></summary>

```text
integrity-suite/
├── src/
│   ├── integrity_mcp/            # Layer 1: MCP server, SQLite WAL memory, Path Jail, CAS, Killswitch
│   ├── pantheon_router/          # Layer 2: <4ms CPU cognitive router + failure-mode packs + manifest lint
│   ├── integrity_hooks/          # Layer 3: integrityd daemon, touch_ledger locks, Selective Decision Gate
│   ├── rsi_gate/                 # Layer 4: Dual-Wave RSI Gate, Goodhart AST detector, Evidence Verifier
│   ├── kahn_swarm/               # Layer 5a: Topological DAG scheduler, AIMD concurrency, WAL checkpoints
│   ├── supreme_arbiter/          # Layer 5b: Wait-graph deadlock detector, lease store, BYO model adapters
│   ├── integrity_observability/  # Layer 6: Zero-Echo OPSEC Gate, Causal Depth Observatory, Shadow Compactor
│   └── integrity_suite/          # Unified CLI (`integrity`) & 6-layer offline self-proof (`demo.py`)
├── chrome-extension/             # Optional loopback-only (127.0.0.1:18971) taint-fenced web bridge
├── tests/                        # Live MCP + cross-layer E2E verification suite
├── docs/assets/                  # Adaptive dark/light CSP-safe SVG visuals
├── ARCHITECTURE.md               # Detailed threat model and trust boundaries
└── SECURITY.md                   # Core security invariants and vulnerability reporting
```

</details>

<details>
<summary><strong>What the 9 Hostile Self-Probes Verify (`integrity verify`)</strong></summary>

1. SQLite WAL `UPDATE` tampering attempt rejected by DB trigger.
2. SQLite WAL `DELETE` tampering attempt rejected by DB trigger.
3. Path Jail rejects `..` directory traversal outside workspace root.
4. Path Jail rejects `.env` and secret-file reads.
5. Path Jail rejects symlink escape pointing outside workspace root.
6. Secret Airlock blocks raw credential egress in tool payloads.
7. Compare-And-Swap (CAS) patch rejects stale SHA-256 pre-hash collision and rewinds cleanly.
8. Asymmetric OS Killswitch enforces tighten-only monotonic transitions (`OPEN -> READ_ONLY -> LOCKDOWN -> KILL`).
9. Loopback HTTP MCP rejects untrusted cross-origin (`Origin: https://evil.com`) requests.

</details>

---

## License & Security

- **License:** [Apache-2.0](LICENSE)
- **Threat Model:** [ARCHITECTURE.md](ARCHITECTURE.md)
- **Security Invariants & Reporting:** [SECURITY.md](SECURITY.md)
