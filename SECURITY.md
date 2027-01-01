# Security Policy

## Core Security Invariants

Integrity Suite is designed around **fail-closed mechanical enforcement** outside the LLM context window:

1. **Zero-Echo Secret Hygiene:** Scanners (`integrity_observability.public_opsec_gate`, `integrity_mcp.workspace`, `kahn_swarm.policy`) never echo raw matched credentials, private keys, or denylist literals into stdout, logs, JSON reports, or exceptions.
2. **Append-Only Audit Memory:** `integrity_mcp.memory` enforces SQLite WAL triggers that physically reject `UPDATE` and `DELETE` against committed audit events.
3. **Cross-Platform Path Jail:** Workspace file operations normalize real paths and reject `..` traversal, symlink escapes, `.env*`, `.git`, private keys, and Windows UNC/ADS paths.
4. **Asymmetric Tighten-Only Killswitch:** Any worker or agent may escalate posture (`OPEN -> READ_ONLY -> LOCKDOWN -> KILL`); loosening posture requires out-of-band human terminal intervention.
5. **No Silent Production Authority:** Memory snapshots, auto-approval flags, and agent summaries never grant authorization for production mutations, credential reads, or external publishing.

## Reporting a Vulnerability

If you discover a bypass in Path Jail, Goodhart AST detection, SQLite immutability, or the OPSEC scanner, please open a private security report or contact the repository maintainer directly with a minimal reproducible proof-of-concept.
