#!/usr/bin/env python3
"""Tworzy katalog runu QA Bots i run.json.

Użycie:
  python new_run.py <katalog .qa-bots> <bot> <slug> <zadanie> [--pipeline ID] [--source S ...]
Wypisuje JSON: {"run_id": ..., "dir": ...}
"""
import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path

BOTS = {
    "docs-reviewer", "test-planner", "manual-writer", "pw-architect",
    "auto-writer", "test-runner", "triage-reporter",
}


def slugify(text: str, max_len: int = 40) -> str:
    text = text.replace("ł", "l").replace("Ł", "L")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return (text[:max_len].rstrip("-")) or "zadanie"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("qa_dir")
    p.add_argument("bot")
    p.add_argument("slug")
    p.add_argument("task")
    p.add_argument("--pipeline", default=None)
    p.add_argument("--source", action="append", default=[])
    a = p.parse_args()

    if a.bot not in BOTS:
        print(json.dumps({"error": f"nieznany bot: {a.bot}", "bots": sorted(BOTS)}, ensure_ascii=False))
        return 2

    qa = Path(a.qa_dir)
    if not (qa / "config.md").exists():
        print(json.dumps({"error": f"brak {qa / 'config.md'} — uruchom /qa-bots:qa-init"}, ensure_ascii=False))
        return 2

    now = dt.datetime.now().astimezone()
    base = f"{now:%Y-%m-%d-%H%M}-{a.bot}-{slugify(a.slug)}"
    runs = qa / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    run_id, n = base, 2
    while (runs / run_id).exists():
        run_id, n = f"{base}-{n}", n + 1
    d = runs / run_id
    d.mkdir()

    data = {
        "id": run_id,
        "bot": a.bot,
        "pipeline": a.pipeline,
        "task": a.task,
        "sources": a.source,
        "status": "w toku",
        "started_at": now.isoformat(timespec="seconds"),
        "finished_at": None,
        "artifacts": [],
        "questions": [],
        "summary": None,
        "next": [],
    }
    (d / "run.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"run_id": run_id, "dir": d.as_posix()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
