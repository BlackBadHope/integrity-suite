"""Unified CLI for Integrity Suite (`integrity`)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from integrity_suite import __version__
from integrity_suite.demo import _ensure_subpackage_paths, print_demo_report, run_six_layer_demo


def cmd_demo(args: argparse.Namespace) -> int:
    report = run_six_layer_demo()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_demo_report(report)
    return 0 if report["all_passed"] else 1


def cmd_verify(args: argparse.Namespace) -> int:
    _ensure_subpackage_paths()
    from integrity_mcp.verify import run_self_proof

    res = run_self_proof()
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        ok = bool(res.get("ok") or res.get("all_passed") or res.get("passed"))
        print(f"integrity verify: {'PASS' if ok else 'FAIL'}")
        probes = res.get("probes") or res.get("checks") or {}
        if isinstance(probes, dict):
            for k, v in probes.items():
                print(f"  - {k}: {v}")
        elif isinstance(probes, list):
            for item in probes:
                print(f"  - {item}")
    return 0 if bool(res.get("ok") or res.get("all_passed") or res.get("passed")) else 1


def cmd_route(args: argparse.Namespace) -> int:
    src_root = _ensure_subpackage_paths()
    from router_ctl import MacroMoERouterRuntime

    router = MacroMoERouterRuntime(bank_root=src_root / "pantheon_router")
    res = router.route(args.prompt, k_max=args.top_k)
    candidates = [
        {
            "archetype_id": getattr(c, "archetype_id", str(c)),
            "domain_id": getattr(c, "domain_id", ""),
            "score": round(float(getattr(c, "score", 0.0)), 4),
        }
        for c in (getattr(res, "candidates", None) or [])
    ]
    payload = {
        "prompt": args.prompt,
        "router_mode": getattr(res, "router_mode", "bm25_fallback"),
        "latency_ms": round(float(getattr(res, "latency_ms", 0.0)), 3),
        "candidates": candidates,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Router: {payload['router_mode']} ({payload['latency_ms']} ms)")
        for idx, c in enumerate(candidates, 1):
            print(f"  {idx}. {c['archetype_id']} x {c['domain_id']} (score={c['score']})")
    return 0


def cmd_mcp(args: argparse.Namespace) -> int:
    _ensure_subpackage_paths()
    from integrity_mcp.cli import main as mcp_main

    return int(mcp_main(args.mcp_args) or 0)


def cmd_opsec(args: argparse.Namespace) -> int:
    _ensure_subpackage_paths()
    from integrity_observability.public_opsec_gate import main as opsec_main

    argv = ["--target", args.target]
    if args.json:
        argv.append("--json")
    if args.denylist:
        argv.extend(["--denylist", args.denylist])
    else:
        argv.append("--allow-missing-denylist")
    return int(opsec_main(argv) or 0)


def cmd_goodhart(args: argparse.Namespace) -> int:
    from integrity_suite.goodhart_cli import run_goodhart_git_check

    report = run_goodhart_git_check(args.repo, base_ref=args.base, head_ref=args.head)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        print(
            f"[integrity-goodhart] {status} | base={report['base_ref']} head={report['head_ref']} "
            f"checked_py={report['checked_files']} violations={len(report['violations'])}"
        )
        for v in report["violations"]:
            print(f"  - {v}")
    return 0 if report["ok"] else 1


def cmd_status(args: argparse.Namespace) -> int:
    src_root = _ensure_subpackage_paths()
    pkgs = [
        "integrity_mcp",
        "pantheon_router",
        "integrity_hooks",
        "rsi_gate",
        "kahn_swarm",
        "supreme_arbiter",
        "integrity_observability",
    ]
    status = {
        "version": __version__,
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "packages": {p: (src_root / p).is_dir() for p in pkgs},
    }
    if args.json:
        print(json.dumps(status, indent=2))
    else:
        print(f"Integrity Suite v{__version__} (Python {status['python']} on {status['platform']})")
        for p, ok in status["packages"].items():
            print(f"  [{'OK' if ok else 'MISSING'}] {p}")
    return 0 if all(status["packages"].values()) else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="integrity",
        description="Integrity Suite — 6-layer local execution guardrails, cognitive routing & swarm orchestration.",
    )
    p.add_argument("--version", action="version", version=f"integrity-suite {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="Run the 6-layer offline live architecture proof (0 API keys).")
    p_demo.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    p_demo.set_defaults(func=cmd_demo)

    p_ver = sub.add_parser("verify", help="Run the 9-probe hostile self-proof on Integrity Core.")
    p_ver.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    p_ver.set_defaults(func=cmd_verify)

    p_route = sub.add_parser("route", help="Route an engineering task via the <4ms CPU PANTHEON router.")
    p_route.add_argument("prompt", help="Task description to route.")
    p_route.add_argument("--top-k", type=int, default=3, help="Number of candidates (default: 3).")
    p_route.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    p_route.set_defaults(func=cmd_route)

    p_opsec = sub.add_parser("opsec", help="Scan a repository with the Zero-Echo OPSEC & PII Gate.")
    p_opsec.add_argument("--target", default=".", help="Directory to scan (default: current directory).")
    p_opsec.add_argument("--denylist", default="", help="Optional private denylist JSON path.")
    p_opsec.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    p_opsec.set_defaults(func=cmd_opsec)

    p_gh = sub.add_parser("goodhart", help="Check git diff of Python files for AST Goodhart test-cheating.")
    p_gh.add_argument("--repo", default=".", help="Git repository path (default: current directory).")
    p_gh.add_argument("--base", default="", help="Base git ref (default: HEAD~1 if available).")
    p_gh.add_argument("--head", default="HEAD", help="Head git ref (default: HEAD).")
    p_gh.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    p_gh.set_defaults(func=cmd_goodhart)

    p_mcp = sub.add_parser("mcp", help="Launch the stdio MCP 2025-03-26 server.")
    p_mcp.add_argument("mcp_args", nargs=argparse.REMAINDER, help="Arguments forwarded to integrity-mcp.")
    p_mcp.set_defaults(func=cmd_mcp)

    p_st = sub.add_parser("status", help="Show installed Integrity Suite package health.")
    p_st.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    p_st.set_defaults(func=cmd_status)
    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
