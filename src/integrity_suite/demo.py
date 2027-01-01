"""Five-Minute Architect's Tour — 100% offline live proof across all 6 layers.

Zero API keys required. Exercises real production code (zero mocked verdicts):
  Layer 1: integrity_mcp        -> 9 hostile self-proof probes (SQLite WAL immutability, Path Jail, Secret Airlock, CAS, Killswitch)
  Layer 2: pantheon_router      -> <4ms CPU cognitive routing (Archetype x Domain) + manifest verification
  Layer 3: integrity_hooks      -> Selective Human Decision Gate hard-rule wall (local reversible vs prod/secret)
  Layer 4: rsi_gate             -> Goodhart AST cheat detector catching weakened test assertions + Dual-Wave contract
  Layer 5: kahn_swarm + arbiter -> DAG cycle validation + deadlock cycle detection + BYO dry-run worker execution
  Layer 6: observability        -> Zero-Echo OPSEC scanner blocking synthetic leaked credentials without echoing raw values
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path
from typing import Any


def _ensure_subpackage_paths() -> Path:
    src_root = Path(__file__).resolve().parent.parent
    for sub in (src_root, src_root / "pantheon_router", src_root / "rsi_gate", src_root / "supreme_arbiter"):
        s = str(sub)
        if s not in sys.path:
            sys.path.insert(0, s)
    return src_root


def run_six_layer_demo() -> dict[str, Any]:
    src_root = _ensure_subpackage_paths()
    t_start = time.perf_counter()
    report: dict[str, Any] = {"layers": {}, "all_passed": False}

    # --- LAYER 1: Integrity Core (MCP + SQLite WAL + Path Jail + Killswitch) ---
    from integrity_mcp.verify import run_self_proof

    t0 = time.perf_counter()
    proof = run_self_proof()
    l1_ok = bool(proof.get("ok") or proof.get("all_passed") or proof.get("passed"))
    probes = proof.get("probes") or proof.get("checks") or {}
    report["layers"]["1_integrity_core"] = {
        "ok": l1_ok,
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "probe_count": len(probes) if isinstance(probes, (dict, list)) else 0,
        "summary": "SQLite WAL immutability, Path Jail (.env/symlink/traversal), Secret Airlock, CAS rewind, tighten-only Killswitch",
    }

    # --- LAYER 2: PANTHEON <4ms CPU Cognitive Router ---
    from router_ctl import MacroMoERouterRuntime

    bank_root = src_root / "pantheon_router"
    t_init0 = time.perf_counter()
    router = MacroMoERouterRuntime(bank_root=bank_root)
    init_ms = round((time.perf_counter() - t_init0) * 1000.0, 2)
    t0 = time.perf_counter()
    route_res = router.route(
        "Audit SQLite WAL lock contention and path traversal boundary in a concurrent MCP server",
        k_max=3,
    )
    l2_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    top_candidates = [
        {
            "archetype": getattr(c, "archetype_id", str(c)),
            "domain": getattr(c, "domain_id", ""),
            "score": round(float(getattr(c, "score", 0.0)), 4),
        }
        for c in (getattr(route_res, "candidates", None) or [])[:3]
    ]
    l2_ok = len(top_candidates) >= 1 and l2_ms < 4.0
    report["layers"]["2_pantheon_router"] = {
        "ok": l2_ok,
        "duration_ms": l2_ms,
        "init_ms": init_ms,
        "router_mode": getattr(route_res, "router_mode", "bm25_fallback"),
        "top_professions": top_candidates,
        "summary": "Deterministic <4ms CPU routing (0 MiB VRAM) mapping problem to Archetype x Domain failure packs",
    }

    # --- LAYER 3: Integrity Hooks & Selective Human Decision Gate ---
    from integrity_hooks.decision_gate import SelectiveDecisionGate

    t0 = time.perf_counter()
    gate = SelectiveDecisionGate(threshold=0.85, mode="selective")
    local_ok = gate.evaluate("Run pytest on tests/test_parser.py", reversible=True, confidence=0.96, target_scope="local")
    prod_blocked = gate.evaluate("Deploy database migration and read .env production credentials", reversible=False, confidence=0.99, target_scope="local")
    l3_ok = (local_ok.action == "AUTO_PROCEED") and (prod_blocked.action == "ESCALATE_HUMAN") and ("secrets_and_auth" in prod_blocked.protected_classes)
    report["layers"]["3_integrity_hooks"] = {
        "ok": l3_ok,
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "reversible_local_action": local_ok.action,
        "prod_secret_action": prod_blocked.action,
        "triggered_walls": list(prod_blocked.protected_classes),
        "summary": "Hard-rule wall auto-clears safe reversible local work while mechanically escalating prod/secret/hook actions",
    }

    # --- LAYER 4: Dual-Wave RSI Gate & Goodhart AST Cheat Detector ---
    from rsi_gate.convergence_gate import check_goodhart_ast

    t0 = time.perf_counter()
    before_test = (
        "def test_auth_rejects_expired_token():\n"
        "    resp = verify_token('expired')\n"
        "    assert resp.status == 401\n"
        "    assert resp.error == 'token_expired'\n"
    )
    cheated_test = (
        "def test_auth_rejects_expired_token():\n"
        "    resp = verify_token('expired')\n"
        "    assert True\n"
    )
    goodhart_flags = check_goodhart_ast(before_test, cheated_test, file_path="tests/test_auth.py", is_test_file=True)
    l4_ok = len(goodhart_flags) >= 1
    report["layers"]["4_rsi_convergence_gate"] = {
        "ok": l4_ok,
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "goodhart_violations_caught": goodhart_flags,
        "summary": "AST Goodhart detector catches an agent weakening test assertions ('assert True') to fake green CI",
    }

    # --- LAYER 5: Kahn DAG Swarm + Supreme Arbiter Lock Arbitration ---
    from kahn_swarm.core import GraphCycleError, GraphValidator
    from supreme_arbiter.adapters import DryRunAdapter
    from supreme_arbiter.lock_arbitrator import detect_deadlock_cycle

    t0 = time.perf_counter()
    # 5a. Valid diamond DAG passes
    GraphValidator.validate([("plan", "worker_a"), ("plan", "worker_b"), ("worker_a", "merge"), ("worker_b", "merge")])
    # 5b. Cyclic DAG rejected fail-closed
    cycle_caught = False
    try:
        GraphValidator.validate([("a", "b"), ("b", "c"), ("c", "a")])
    except GraphCycleError:
        cycle_caught = True
    # 5c. Arbiter detects A <-> B lock deadlock
    deadlock = detect_deadlock_cycle("agent_alpha", {"agent_alpha": "agent_beta", "agent_beta": "agent_alpha"})
    # 5d. Clean BYO adapter executes offline
    worker_res = DryRunAdapter().execute("task-demo-1", "Verify lock-free diamond merge")
    l5_ok = cycle_caught and (len(deadlock) >= 2) and worker_res.ok
    report["layers"]["5_swarm_and_arbiter"] = {
        "ok": l5_ok,
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "dag_cycle_rejected": cycle_caught,
        "deadlock_cycle_detected": deadlock,
        "byo_adapter_ok": worker_res.ok,
        "summary": "Kahn DAG validator rejects cyclic plans; Supreme Arbiter catches A<->B lock deadlocks; BYO adapter runs cleanly",
    }

    # --- LAYER 6: Zero-Echo OPSEC & PII Gate ---
    from integrity_observability import public_opsec_gate as opsec

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="integrity_opsec_demo_") as td:
        poisoned = Path(td) / "leaked_config.py"
        # Construct synthetic token dynamically so this demo source itself contains zero secret literals
        fake_key = "sk-" + ("A1b2C3d4E5f6" * 3)
        poisoned.write_text(f'API_KEY = "{fake_key}"\n', encoding="utf-8")
        scan_report, exit_code = opsec.scan_repository(Path(td), allow_missing_denylist=True)
        findings = scan_report.get("findings", [])
        # Verify Zero-Echo invariant: raw fake_key MUST NOT appear anywhere in report JSON
        serialized = json.dumps(scan_report)
        zero_echo_ok = (exit_code == 1) and (len(findings) >= 1) and (fake_key not in serialized)
    report["layers"]["6_observability_opsec"] = {
        "ok": zero_echo_ok,
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "synthetic_leaks_blocked": len(findings),
        "zero_echo_verified": zero_echo_ok,
        "summary": "Zero-Echo OPSEC Gate catches credential leaks and reports only rule_id + SHA-256 prefix without echoing secrets",
    }

    report["all_passed"] = all(layer["ok"] for layer in report["layers"].values())
    report["total_duration_ms"] = round((time.perf_counter() - t_start) * 1000.0, 2)
    return report


def print_demo_report(report: dict[str, Any]) -> None:
    print("\n=== INTEGRITY SUITE — 6-LAYER LIVE ARCHITECTURE PROOF (0 API KEYS) ===")
    for name, info in report["layers"].items():
        status = "PASS" if info["ok"] else "FAIL"
        print(f"  [{status}] {name:26s} ({info['duration_ms']:6.2f} ms) — {info['summary']}")
    overall = "ALL 6 LAYERS VERIFIED" if report["all_passed"] else "FAILURES DETECTED"
    print(f"=== RESULT: {overall} in {report['total_duration_ms']} ms ===\n")
