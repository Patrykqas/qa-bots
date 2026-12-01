#!/usr/bin/env python3
"""Sprawdza, które skille QA, z których korzystają boty, są zainstalowane.

Użycie: python check_skills.py [katalog projektu]

Szuka w ~/.claude/skills, ~/.agents/skills oraz <projekt>/.claude/skills.
Brak skilla nie blokuje botów — pracują wtedy na własnych instrukcjach,
a Wykonawca nie uruchomi testu wymagającego brakującego skilla.
"""
import sys
from pathlib import Path

SKILLS = {
    "Recenzent dokumentacji": ["risk-based-testing", "test-case-management", "shift-left-testing"],
    "Planista": ["test-planning", "test-strategy", "risk-based-testing", "test-environments"],
    "Autor scenariuszy": ["test-case-management", "exploratory-testing"],
    "Architekt Playwright": ["playwright-automation", "ci-cd-integration", "test-environments",
                             "test-data-management", "api-testing"],
    "Autor testów": ["ai-test-generation", "playwright-automation", "api-testing", "mobile-testing",
                     "test-reliability", "selector-drift-recovery"],
    "Wykonawca": ["exploratory-testing", "agentic-browser-testing", "accessibility-testing",
                  "performance-testing", "security-testing", "api-testing", "visual-testing",
                  "cross-browser-testing", "contract-testing", "payment-testing", "email-testing",
                  "mobile-testing", "mobile-load-testing", "web-ux-doc-audit",
                  "mobile-exploratory-testing", "mobile-factory-settings-testing"],
    "Triage i raporty": ["ai-bug-triage", "bug-reproduction", "release-readiness",
                         "qa-report-humanizer", "qa-metrics"],
    "QA Lead": ["qa-do", "qa-project-context"],
}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    project = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    roots = [Path.home() / ".claude" / "skills", Path.home() / ".agents" / "skills",
             project / ".claude" / "skills"]
    installed = {p.parent.name for r in roots if r.exists() for p in r.glob("*/SKILL.md")}
    missing_any = False
    for bot, names in SKILLS.items():
        missing = [n for n in names if n not in installed]
        ok = len(names) - len(missing)
        print(f"{bot:24} {ok}/{len(names)}" + (f"  brak: {', '.join(missing)}" if missing else ""))
        missing_any |= bool(missing)
    if missing_any:
        print("\nBoty działają i bez nich, ale z mniejszą wiedzą. Szczegóły: README, sekcja „Wymagania”.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
