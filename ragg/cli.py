"""CLI: python -m ragg ask "question" --role employee"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import Assistant
from .providers import make_generator

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ragg")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ask", help="ask a question as a given role")
    a.add_argument("question")
    a.add_argument("--role", default="employee", choices=["employee", "hr", "finance", "admin"])
    a.add_argument("--user", default="cli-user")
    a.add_argument("--corpus", default=str(ROOT / "data" / "corpus"))
    a.add_argument("--audit", default=str(ROOT / "logs" / "audit.jsonl"))
    a.add_argument("--provider", default=None, help="extractive (default) | ollama | gemini")
    args = p.parse_args(argv)

    bot = Assistant(args.corpus, make_generator(args.provider), args.audit)
    ans = bot.ask(args.question, args.role, args.user)
    print(f"[{ans.decision}] {ans.text}")
    for c in ans.citations:
        print(f"  [{c['n']}] {c['ref']}  ({c['doc_id']})")
    return 0
