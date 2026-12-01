#!/usr/bin/env python3
"""Skanuje .qa-bots/runs/*/run.json i needs-you.md.

Użycie:
  python run_index.py <katalog .qa-bots>             -> zapisuje index.json, wypisuje JSON
  python run_index.py <katalog .qa-bots> --summary   -> krótkie podsumowanie tekstowe
"""
import argparse
import json
import re
import sys
from pathlib import Path

STATUSES = ["czeka na Ciebie", "w toku", "błąd", "zakończony"]


def load_runs(qa: Path) -> list[dict]:
    runs = []
    for f in sorted((qa / "runs").glob("*/run.json")):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as e:
            r = {"id": f.parent.name, "status": "błąd", "summary": f"niepoprawny run.json: {e}"}
        r.setdefault("id", f.parent.name)
        r["dir"] = f.parent.relative_to(qa.parent).as_posix() if qa.is_absolute() else f.parent.as_posix()
        # artefakty, których bot nie wpisał, też pokaż
        listed = set(r.get("artifacts") or [])
        extra = [p.name for p in sorted(f.parent.iterdir()) if p.is_file() and p.name != "run.json" and p.name not in listed]
        r["files"] = sorted(listed | set(extra))
        runs.append(r)
    runs.sort(key=lambda r: r.get("started_at") or r["id"], reverse=True)
    return runs


ENTRY = re.compile(r"^###\s*\[(OTWARTE|ZAMKNIĘTE|ZAMKNIETE)\]\s*(.+)$")


def load_needs(qa: Path) -> list[dict]:
    f = qa / "needs-you.md"
    if not f.exists():
        return []
    items, cur = [], None
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith(">"):
            continue  # instrukcja formatu w nagłówku pliku
        m = ENTRY.match(line.strip())
        if m:
            parts = [p.strip() for p in m.group(2).split("·")]
            cur = {
                "open": m.group(1) == "OTWARTE",
                "run_id": parts[0] if parts else "",
                "bot": parts[1] if len(parts) > 1 else "",
                "title": " · ".join(parts[2:]) if len(parts) > 2 else m.group(2),
                "body": [],
            }
            items.append(cur)
        elif cur is not None and line.startswith("## "):
            cur = None
        elif cur is not None and line.strip():
            cur["body"].append(line.strip())
    return items


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("qa_dir")
    p.add_argument("--summary", action="store_true")
    a = p.parse_args()
    qa = Path(a.qa_dir).resolve()
    if not qa.exists():
        print(f"Brak {qa} — uruchom /qa-bots:qa-init", file=sys.stderr)
        return 2

    runs, needs = load_runs(qa), load_needs(qa)
    idx = {
        "project": qa.parent.name,
        "runs": runs,
        "needs_you": needs,
        "counts": {s: sum(1 for r in runs if r.get("status") == s) for s in STATUSES},
    }
    (qa / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")

    if a.summary:
        open_q = [n for n in needs if n["open"]]
        print(f"Projekt: {idx['project']}")
        print(f"Czeka na Ciebie: {len(open_q)} pytań")
        for n in open_q:
            print(f"  - [{n['bot']}] {n['title']} ({n['run_id']})")
        print("Runy: " + ", ".join(f"{s}: {c}" for s, c in idx["counts"].items()))
        for r in runs[:5]:
            print(f"  - {r['id']} · {r.get('status')} · {r.get('summary') or r.get('task') or ''}"[:160])
    else:
        print(json.dumps(idx, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
