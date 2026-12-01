#!/usr/bin/env python3
"""Buduje .qa-bots/home.html — ekran Home zespołu QA Bots (Czeka na Ciebie, w toku, historia runów, boty).

Użycie: python build_home.py <katalog .qa-bots> [--out home.html]
"""
import argparse
import datetime as dt
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_index import load_needs, load_runs  # noqa: E402

BOTS = [
    ("docs-reviewer", "Recenzent dokumentacji", "Weryfikacja wymagań, AC, pytania do PO"),
    ("test-planner", "Planista", "Plan testów, ryzyka, szacunek"),
    ("manual-writer", "Autor scenariuszy", "Przypadki manualne, eksport TCM"),
    ("pw-architect", "Architekt Playwright", "Konfiguracja frameworka i CI"),
    ("auto-writer", "Autor testów auto", "Kod testów Playwright / mobile"),
    ("test-runner", "Wykonawca", "Suity i testy z wybranym skillem"),
    ("triage-reporter", "Triage i raporty", "Błędy, raport, gotowość do wydania"),
]
STATUS_CLASS = {"czeka na Ciebie": "wait", "w toku": "run", "zakończony": "ok", "błąd": "err"}

CSS = """
:root{--bg:#f7f7f5;--card:#fff;--text:#1d1d1b;--muted:#6b6b66;--line:#e4e3de;--accent:#2f5bd3;
--ok:#1f7a4d;--ok-bg:#e3f3ea;--run:#2f5bd3;--run-bg:#e6ecfb;--wait:#9a5b00;--wait-bg:#fdf0d9;--err:#b42318;--err-bg:#fde7e5}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#151514;--card:#1f1f1d;--text:#ecebe6;--muted:#a3a29b;
--line:#33332f;--accent:#8aa8ff;--ok:#6fd39d;--ok-bg:#183326;--run:#8aa8ff;--run-bg:#1d2643;--wait:#f2b660;--wait-bg:#3a2a12;--err:#ff8a80;--err-bg:#3d1b18;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#151514;--card:#1f1f1d;--text:#ecebe6;--muted:#a3a29b;--line:#33332f;--accent:#8aa8ff;
--ok:#6fd39d;--ok-bg:#183326;--run:#8aa8ff;--run-bg:#1d2643;--wait:#f2b660;--wait-bg:#3a2a12;--err:#ff8a80;--err-bg:#3d1b18;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding-block:28px 64px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.card,td{min-width:0;overflow-wrap:anywhere}h1,h3{text-wrap:balance}td:first-child{font-variant-numeric:tabular-nums;white-space:nowrap}
header{display:flex;flex-wrap:wrap;gap:8px 24px;align-items:baseline;justify-content:space-between;margin-bottom:24px}
h1{font-size:24px;margin:0}h2{font-size:15px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:32px 0 12px}
.muted{color:var(--muted)}.counts{display:flex;gap:8px;flex-wrap:wrap}
.pill{display:inline-block;padding:2px 10px;border-radius:999px;font-size:13px;font-weight:600;white-space:nowrap}
.wait{color:var(--wait);background:var(--wait-bg)}.run{color:var(--run);background:var(--run-bg)}
.ok{color:var(--ok);background:var(--ok-bg)}.err{color:var(--err);background:var(--err-bg)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:10px}
.card h3{margin:0 0 4px;font-size:15px}.card p{margin:2px 0}.meta{font-size:13px;color:var(--muted)}
.bots{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}
.bots .card{margin:0}code{font:13px ui-monospace,Consolas,monospace;background:var(--bg);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top;font-size:14px}
th{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
tr:last-child td{border-bottom:0}.files{font-size:12px;color:var(--muted)}
.empty{color:var(--muted);font-style:italic}
@media (max-width:640px){table,thead,tbody,tr,td{display:block}thead{display:none}tr{border-bottom:1px solid var(--line)}
td{border:0;padding:4px 12px}td:first-child{padding-top:10px}td:last-child{padding-bottom:10px}}
"""


def e(x) -> str:
    return html.escape(str(x if x is not None else ""))


def fmt_time(s):
    if not s:
        return ""
    try:
        return dt.datetime.fromisoformat(s).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return s


def pill(status):
    return f'<span class="pill {STATUS_CLASS.get(status, "run")}">{e(status or "?")}</span>'


def build(qa: Path) -> str:
    runs, needs = load_runs(qa), load_needs(qa)
    project = qa.parent.name
    open_q = [n for n in needs if n["open"]]
    active = [r for r in runs if r.get("status") in ("w toku", "czeka na Ciebie")]
    counts = {s: sum(1 for r in runs if r.get("status") == s) for s in STATUS_CLASS}
    last_by_bot = {}
    for r in runs:
        last_by_bot.setdefault(r.get("bot"), r)

    parts = [f"""<title>QA Bots · {e(project)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>{CSS}</style>
<main lang="pl"><header><div><h1>QA Bots · {e(project)}</h1>
<div class="muted">Zaktualizowano {dt.datetime.now():%Y-%m-%d %H:%M} · {len(runs)} runów</div></div>
<div class="counts">{''.join(f'<span class="pill {c}">{e(s)}: {counts[s]}</span>' for s, c in STATUS_CLASS.items())}</div></header>"""]

    parts.append(f"<h2>Czeka na Ciebie ({len(open_q)})</h2>")
    if open_q:
        for n in open_q:
            body = "".join(f"<p>{e(b.lstrip('- '))}</p>" for b in n["body"][:6])
            parts.append(f'<div class="card"><h3>{e(n["title"])}</h3><div class="meta">{e(n["bot"])} · <code>{e(n["run_id"])}</code></div>{body}</div>')
        parts.append('<p class="meta">Odpowiedz, uruchamiając <code>/qa-bots:qa</code> — QA Lead zada te pytania.</p>')
    else:
        parts.append('<p class="empty">Nic nie czeka na Twoją decyzję.</p>')

    parts.append(f"<h2>W toku ({len(active)})</h2>")
    if active:
        for r in active:
            parts.append(f'<div class="card"><h3>{e(r.get("task") or r["id"])}</h3><p>{pill(r.get("status"))} '
                         f'<span class="meta">{e(r.get("bot"))} · od {e(fmt_time(r.get("started_at")))}</span></p></div>')
    else:
        parts.append('<p class="empty">Brak aktywnych runów.</p>')

    parts.append("<h2>Boty</h2><div class='bots'>")
    for key, name, desc in BOTS:
        last = last_by_bot.get(key)
        last_html = (f'<p class="meta">Ostatnio: {e(fmt_time(last.get("started_at")))} {pill(last.get("status"))}</p>'
                     if last else '<p class="meta">Jeszcze nie pracował</p>')
        parts.append(f'<div class="card"><h3>{e(name)}</h3><p class="meta">{e(desc)}</p>{last_html}</div>')
    parts.append("</div>")

    parts.append("<h2>Historia</h2>")
    if runs:
        parts.append("<table><thead><tr><th>Start</th><th>Bot</th><th>Zadanie / wynik</th><th>Status</th></tr></thead><tbody>")
        for r in runs[:200]:
            files = ", ".join(r.get("files", [])[:8])
            parts.append(f'<tr><td>{e(fmt_time(r.get("started_at")))}</td><td>{e(r.get("bot"))}</td>'
                         f'<td><strong>{e(r.get("task"))}</strong><br>{e(r.get("summary") or "")}'
                         f'<div class="files"><code>{e(r.get("dir"))}</code>{(" · " + e(files)) if files else ""}</div></td>'
                         f'<td>{pill(r.get("status"))}</td></tr>')
        parts.append("</tbody></table>")
    else:
        parts.append('<p class="empty">Brak runów. Zacznij od <code>/qa-bots:qa &lt;zadanie&gt;</code>.</p>')

    parts.append("</main>")
    return "\n".join(parts)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("qa_dir")
    p.add_argument("--out", default=None)
    a = p.parse_args()
    qa = Path(a.qa_dir).resolve()
    if not (qa / "runs").exists():
        print(f"Brak {qa / 'runs'} — uruchom /qa-bots:qa-init", file=sys.stderr)
        return 2
    out = Path(a.out) if a.out else qa / "home.html"
    out.write_text(build(qa), encoding="utf-8")
    print(out.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
