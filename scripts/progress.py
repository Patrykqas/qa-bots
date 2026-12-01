#!/usr/bin/env python3
"""Zgłasza krok pracy bota do widoku na żywo (/qa-bots:live).

Użycie:
  python progress.py <katalog runu> "<krok, krótko po polsku>" [--pct 0-100] [--state working|waiting|done|error]

Dopisuje linię JSON do <run>/events.jsonl i aktualizuje pole "progress" w run.json.
Nie zmienia statusu runu — to robi bot w run.json na końcu pracy.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

STATES = ("working", "waiting", "done", "error")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("run_dir")
    p.add_argument("text")
    p.add_argument("--pct", type=int, default=None)
    p.add_argument("--state", choices=STATES, default="working")
    a = p.parse_args()

    run = Path(a.run_dir)
    rj = run / "run.json"
    if not rj.exists():
        print(json.dumps({"error": f"brak {rj}"}, ensure_ascii=False))
        return 2

    pct = None if a.pct is None else max(0, min(100, a.pct))
    ev = {
        "ts": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "text": a.text.strip()[:140],
        "pct": pct,
        "state": a.state,
    }
    with (run / "events.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")

    try:
        data = json.loads(rj.read_text(encoding="utf-8"))
        prev = data.get("progress") or {}
        data["progress"] = {**ev, "pct": pct if pct is not None else prev.get("pct")}
        rj.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except (json.JSONDecodeError, OSError) as e:  # zdarzenie i tak zapisane
        print(json.dumps({"warning": f"run.json nie zaktualizowany: {e}"}, ensure_ascii=False))
        return 0

    print(json.dumps({"ok": True}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
