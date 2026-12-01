#!/usr/bin/env python3
"""Eksport scenariuszy QA Bots (scenariusze.md) do CSV pod TCM lub XLSX.

Użycie:
  python export_cases.py <scenariusze.md> --format testrail|xray|zephyr|qase|generic --out <katalog> [--xlsx]

Format wejścia (patrz templates/scenariusze.md):
  ## TC-001: Tytuł
  - **Pole:** wartość
  | # | Krok | Oczekiwany wynik |
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

HEAD = re.compile(r"^##\s+([A-Za-z]+-\d+)\s*[:\-–]\s*(.+)$")
FIELD = re.compile(r"^-\s+\*\*(.+?):\*\*\s*(.*)$")
ROW = re.compile(r"^\|(.+)\|\s*$")

FIELD_KEYS = {
    "wymaganie": "requirement", "priorytet": "priority", "typ": "type",
    "kandydat do automatyzacji": "automation", "warunki wstępne": "preconditions",
    "warunki wstepne": "preconditions", "dane testowe": "data",
}

PRIORITY = {  # PL -> nazwy w narzędziach
    "krytyczny": ("Critical", "Highest", "High", "critical"),
    "wysoki": ("High", "High", "High", "high"),
    "średni": ("Medium", "Medium", "Normal", "medium"),
    "sredni": ("Medium", "Medium", "Normal", "medium"),
    "niski": ("Low", "Low", "Low", "low"),
}


def parse(md: str) -> list[dict]:
    cases, cur = [], None
    for raw in md.splitlines():
        line = raw.strip()
        m = HEAD.match(line)
        if m:
            cur = {"id": m.group(1), "title": m.group(2).strip(), "steps": []}
            cases.append(cur)
            continue
        if re.match(r"^#{1,2}\s", line):  # inny nagłówek (np. „## Luki”) kończy bieżący przypadek
            cur = None
            continue
        if cur is None:
            continue
        m = FIELD.match(line)
        if m:
            key = FIELD_KEYS.get(m.group(1).strip().lower())
            if key:
                cur[key] = m.group(2).strip()
            continue
        m = ROW.match(line)
        if m:
            cells = [c.strip().replace("\x00", "|") for c in m.group(1).replace("\\|", "\x00").split("|")]
            if len(cells) < 3 or set("".join(cells)) <= set("-: "):
                continue
            if cells[0] in ("#", "Nr", "nr"):
                continue
            cur["steps"].append({"step": cells[1], "expected": cells[2]})
    return cases


def prio(case: dict, idx: int) -> str:
    p = (case.get("priority") or "").strip().lower()
    return PRIORITY.get(p, (case.get("priority") or "",) * 4)[idx]


def numbered(steps, key):
    return "\n".join(f"{i}. {s[key]}" for i, s in enumerate(steps, 1))


def rows_for(fmt: str, cases: list[dict], section: str = "QA Bots"):
    if fmt == "testrail":  # TestRail CSV import, szablon "Test Case (Steps)", kroki w osobnych wierszach
        header = ["ID", "Title", "Section", "Priority", "Type", "References", "Preconditions",
                  "Steps (Step)", "Steps (Expected Result)"]
        out = []
        for c in cases:
            for i, s in enumerate(c["steps"] or [{"step": "", "expected": ""}]):
                first = i == 0
                out.append([c["id"] if first else "", c["title"] if first else "", section if first else "",
                            prio(c, 0) if first else "", c.get("type", "") if first else "",
                            c.get("requirement", "") if first else "",
                            "\n".join(x for x in [c.get("preconditions", ""), c.get("data", "") and f"Dane: {c['data']}"] if x) if first else "",
                            s["step"], s["expected"]])
        return header, out
    if fmt == "xray":  # Xray Test Case Importer: wiersze kroków łączone po Test ID
        header = ["Test ID", "Summary", "Priority", "Labels", "Requirement", "Precondition", "Action", "Data", "Result"]
        out = []
        for n, c in enumerate(cases, 1):
            for s in c["steps"] or [{"step": "", "expected": ""}]:
                out.append([n, f"{c['id']} {c['title']}", prio(c, 1), "qa-bots", c.get("requirement", ""),
                            c.get("preconditions", ""), s["step"], c.get("data", ""), s["expected"]])
        return header, out
    if fmt == "zephyr":  # Zephyr Scale CSV: kroki w kolejnych wierszach pod jednym Name
        header = ["Name", "Objective", "Precondition", "Priority", "Labels", "Coverage (Issues)",
                  "Test Script (Step-by-Step) - Step", "Test Script (Step-by-Step) - Test Data",
                  "Test Script (Step-by-Step) - Expected Result"]
        out = []
        for c in cases:
            for i, s in enumerate(c["steps"] or [{"step": "", "expected": ""}]):
                first = i == 0
                out.append([f"{c['id']} {c['title']}" if first else "", c.get("type", "") if first else "",
                            c.get("preconditions", "") if first else "", prio(c, 2) if first else "",
                            "qa-bots" if first else "", c.get("requirement", "") if first else "",
                            s["step"], c.get("data", "") if first else "", s["expected"]])
        return header, out
    if fmt == "qase":  # Qase CSV: kroki jako listy numerowane w jednej komórce
        header = ["title", "description", "preconditions", "priority", "type", "automation",
                  "steps_actions", "steps_result", "steps_data"]
        out = [[f"{c['id']} {c['title']}", f"Wymaganie: {c.get('requirement', '')}", c.get("preconditions", ""),
                prio(c, 3), c.get("type", ""), c.get("automation", ""),
                numbered(c["steps"], "step"), numbered(c["steps"], "expected"), c.get("data", "")] for c in cases]
        return header, out
    header = ["ID", "Tytuł", "Wymaganie", "Priorytet", "Typ", "Automatyzacja", "Warunki wstępne",
              "Dane testowe", "Kroki", "Oczekiwane wyniki"]
    out = [[c["id"], c["title"], c.get("requirement", ""), c.get("priority", ""), c.get("type", ""),
            c.get("automation", ""), c.get("preconditions", ""), c.get("data", ""),
            numbered(c["steps"], "step"), numbered(c["steps"], "expected")] for c in cases]
    return header, out


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("--format", default="generic", choices=["testrail", "xray", "zephyr", "qase", "generic"])
    p.add_argument("--out", default=None)
    p.add_argument("--xlsx", action="store_true")
    p.add_argument("--section", default="QA Bots", help="sekcja TestRail")
    a = p.parse_args()

    src = Path(a.input)
    cases = parse(src.read_text(encoding="utf-8"))
    if not cases:
        print(json.dumps({"error": "nie znaleziono przypadków (nagłówki '## TC-001: tytuł')"}, ensure_ascii=False))
        return 1
    out_dir = Path(a.out) if a.out else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    header, rows = rows_for(a.format, cases, a.section)

    csv_path = out_dir / f"scenariusze-{a.format}.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:  # BOM: poprawne polskie znaki w Excelu
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    result = {"cases": len(cases), "steps": sum(len(c["steps"]) for c in cases),
              "without_steps": [c["id"] for c in cases if not c["steps"]], "csv": csv_path.as_posix()}

    if a.xlsx:
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Alignment, Font
        except ImportError:
            result["xlsx_error"] = "brak openpyxl (pip install openpyxl)"
        else:
            wb = Workbook()
            ws = wb.active
            ws.title = "Scenariusze"
            ws.append(header)
            for r in rows:
                ws.append(r)
            for cell in ws[1]:
                cell.font = Font(bold=True)
            for row in ws.iter_rows(min_row=2):
                for cell in row:
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(60, max(10, max(len(str(c.value or "")) for c in col) // 2))
            ws.freeze_panes = "A2"
            xlsx_path = out_dir / f"scenariusze-{a.format}.xlsx"
            wb.save(xlsx_path)
            result["xlsx"] = xlsx_path.as_posix()

    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
