#!/usr/bin/env python3
"""Widok na żywo zespołu QA Bots: biuro z postaciami botów.

Użycie: python live_server.py <katalog .qa-bots> [--port 8765] [--host 127.0.0.1]

  GET /             strona biura (live/office.html z pluginu)
  GET /api/state    bieżący stan (JSON)
  GET /api/stream   Server-Sent Events: nowy stan przy każdej zmianie plików w .qa-bots/

Tylko odczyt. Nasłuchuje domyślnie wyłącznie na 127.0.0.1.
"""
import argparse
import datetime as dt
import hashlib
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_index import load_needs, load_runs  # noqa: E402

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
PAGE = PLUGIN_ROOT / "live" / "office.html"

BOTS = ["docs-reviewer", "test-planner", "manual-writer", "pw-architect",
        "auto-writer", "test-runner", "triage-reporter"]
NAMES = {"docs-reviewer": "Recenzent", "test-planner": "Planista", "manual-writer": "Autor scen.",
         "pw-architect": "Architekt PW", "auto-writer": "Autor testów", "test-runner": "Wykonawca",
         "triage-reporter": "Triage"}
STATUS_MAP = {"w toku": "working", "czeka na Ciebie": "waiting", "zakończony": "done", "błąd": "error"}
DONE_FRESH_MIN = 30  # tyle minut po zakończeniu bot jeszcze „świętuje”, potem odpoczywa


def parse_ts(s):
    try:
        return dt.datetime.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def read_events(run_dir: Path, limit: int = 40) -> list[dict]:
    f = run_dir / "events.jsonl"
    if not f.exists():
        return []
    out = []
    for line in f.read_text(encoding="utf-8").splitlines()[-limit:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def build_state(qa: Path) -> dict:
    runs = load_runs(qa)  # najnowsze pierwsze
    needs = [n for n in load_needs(qa) if n["open"]]
    now = dt.datetime.now().astimezone()

    events = []
    for r in runs[:30]:
        for ev in read_events(qa.parent / r["dir"]):
            events.append({**ev, "bot": r.get("bot"), "run": r["id"]})
    events.sort(key=lambda e: e.get("ts") or "")

    bots = {}
    for b in BOTS:
        r = next((x for x in runs if x.get("bot") == b), None)
        if not r:
            bots[b] = {"state": "idle"}
            continue
        state = STATUS_MAP.get(r.get("status"), "working")
        prog = r.get("progress") or {}
        if state == "working" and prog.get("state") == "waiting":
            state = "waiting"
        if state == "done":
            fin = parse_ts(r.get("finished_at"))
            if fin and (now - fin).total_seconds() > DONE_FRESH_MIN * 60:
                state = "idle"
        need = next((n for n in needs if n.get("bot") == b and n.get("run_id") == r["id"]), None)
        if need:
            state = "waiting"
            if prog.get("state") != "waiting":
                prog = {**prog, "text": "Pytanie: " + need["title"]}
        bots[b] = {
            "state": state,
            "run": r["id"],
            "task": r.get("task"),
            "step": prog.get("text") or (r.get("summary") if state in ("done", "idle") else None),
            "pct": 100 if state == "done" else prog.get("pct"),
            "updated": prog.get("ts") or r.get("finished_at") or r.get("started_at"),
        }

    pipeline = None
    if runs:
        pid = runs[0].get("pipeline") or runs[0]["id"]
        members = [r for r in runs if r["id"] == pid or r.get("pipeline") == pid]
        members.sort(key=lambda r: r.get("started_at") or r["id"])
        pipeline = {
            "id": pid,
            "stages": [{"bot": r.get("bot"), "run": r["id"],
                        "state": STATUS_MAP.get(r.get("status"), "working")} for r in members],
        }

    working = [b for b, v in bots.items() if v["state"] == "working"]
    if needs:
        lead = {"state": "waiting", "step": f"Mam dla Ciebie {len(needs)} pyt. — /qa-bots:qa"}
    elif working:
        lead = {"state": "working", "step": "Pilnuję: " + ", ".join(NAMES[b] for b in working)}
    else:
        lead = {"state": "idle", "step": None}
    return {
        "project": qa.parent.name,
        "now": now.isoformat(timespec="seconds"),
        "lead": lead,
        "bots": bots,
        "needs": [{"bot": n["bot"], "title": n["title"], "run": n["run_id"]} for n in needs],
        "pipeline": pipeline,
        "events": events[-60:],
        "counts": {s: sum(1 for r in runs if r.get("status") == s) for s in STATUS_MAP},
    }


def make_handler(qa: Path):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):  # cicho
            pass

        def _send(self, code, body: bytes, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/index.html"):
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/state":
                body = json.dumps(build_state(qa), ensure_ascii=False).encode("utf-8")
                self._send(200, body, "application/json; charset=utf-8")
            elif path == "/api/stream":
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                last, beat = None, 0
                try:
                    while True:
                        st = build_state(qa)
                        key = hashlib.sha1(json.dumps({**st, "now": None}, sort_keys=True).encode()).hexdigest()
                        if key != last:
                            self.wfile.write(f"data: {json.dumps(st, ensure_ascii=False)}\n\n".encode("utf-8"))
                            self.wfile.flush()
                            last = key
                        beat += 1
                        if beat % 15 == 0:
                            self.wfile.write(b": ping\n\n")
                            self.wfile.flush()
                        time.sleep(1)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    return
            else:
                self._send(404, b"not found", "text/plain")

    return H


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("qa_dir")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--host", default="127.0.0.1")
    a = p.parse_args()
    qa = Path(a.qa_dir).resolve()
    if not (qa / "runs").exists():
        print(f"Brak {qa / 'runs'} — uruchom /qa-bots:qa-init", file=sys.stderr)
        return 2
    srv = ThreadingHTTPServer((a.host, a.port), make_handler(qa))
    srv.daemon_threads = True
    print(f"QA Bots live: http://{a.host}:{a.port}/  (projekt: {qa.parent.name}, Ctrl+C kończy)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
