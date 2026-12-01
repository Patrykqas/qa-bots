---
name: qa-init
description: "Zakłada przestrzeń roboczą QA Bots (.qa-bots/) w bieżącym projekcie — konfigurację źródeł, środowisk i TCM, kolejkę „Czeka na Ciebie”, pamięć botów, szablony i katalog runów — oraz wspólny kontekst QA (.agents/qa-project-context.md). Użyj, gdy użytkownik chce zacząć pracę z botami QA w nowym projekcie, pisze „qa-init”, „skonfiguruj boty QA”, albo gdy /qa-bots:qa nie znajduje katalogu .qa-bots/."
argument-hint: "[nazwa projektu]"
---

# QA Bots — inicjalizacja projektu

Cel: po tym kroku każdy bot wie, skąd brać dokumentację, gdzie są środowiska, gdzie pisać testy i gdzie zapisywać wyniki — bez ponownego dopytywania.

Szablony leżą w `${CLAUDE_SKILL_DIR}/templates/`. Katalog projektu: `${CLAUDE_PROJECT_DIR}` (dalej „projekt”).

## 1. Sprawdź stan
- Jeśli `.qa-bots/config.md` już istnieje — nic nie nadpisuj. Przeczytaj go, pokaż, co jest `NIEZNANE`, i uzupełnij tylko luki (krok 3). Brakujące pliki/katalogi dołóż.
- Rozpoznaj projekt: manifesty (`package.json`, `playwright.config.*`, `pom.xml`, `build.gradle`, `pubspec.yaml`, `app.json`, `*.xcodeproj`), katalogi testów, CI (`.github/workflows`, `.gitlab-ci.yml`), `git remote -v`, istniejące `.agents/qa-project-context.md`.

## 2. Utwórz strukturę
```
.qa-bots/
  config.md            ← templates/config.md ({{PROJEKT}} = $ARGUMENTS albo nazwa folderu)
  needs-you.md         ← templates/needs-you.md
  inbox/               ← tu użytkownik wrzuca dokumenty (dodaj pusty .gitkeep)
  runs/                (dodaj .gitkeep)
  templates/           ← skopiuj WSZYSTKIE pliki z templates/ (boty czytają szablony stąd; użytkownik może je dostosować)
  bots/<bot>/MEMORY.md ← templates/bot-memory.md, dla każdego bota:
                         docs-reviewer, test-planner, manual-writer, pw-architect, auto-writer, test-runner, triage-reporter
```
Kopiuj przez Bash (`mkdir -p`, `cp`), potem podmień `{{PROJEKT}}`/`{{BOT}}`.

Jeśli projekt jest repo git: zapytaj (AskUserQuestion), czy `.qa-bots/` ma być w repo, czy w `.git/info/exclude` (domyślnie: `runs/` i `inbox/` wykluczone lokalnie, reszta może być wersjonowana). Nie commituj nic sam.

## 3. Uzupełnij konfigurację
Wypełnij `config.md` tym, co wykryłeś (z podaniem źródła, np. „z playwright.config.ts”). O resztę zapytaj **jedną** serią AskUserQuestion (maks. 4 pytania naraz), tylko o to, co zmienia pracę botów:
1. Typ aplikacji (web / mobile / API — wielokrotny wybór) i środowiska (URL-e dev/staging).
2. Źródła wymagań: pliki w inbox / Jira (projekt, JQL) / Confluence (przestrzeń) / repo docs.
3. TCM: TestRail / Xray / Zephyr Scale / Qase / brak.
4. Repo i katalog testów automatycznych (lub „jeszcze nie ma”).

Hasła: nigdy nie zapisuj w plikach. W `config.md` tylko informacja, gdzie są dane konta testowego (np. „menedżer haseł, wpis X”, „seed w `e2e/fixtures/users.ts`”).

## 4. Konektory
- Jira/Confluence: sprawdź, czy w sesji są narzędzia MCP Atlassian (np. ToolSearch „jira confluence atlassian”). Jeśli nie — zaproponuj podłączenie konektora (narzędzia `mcp-registry`) i zapisz w config „konektor: brak — dokumenty przez inbox”.
- GitHub/GitLab: `gh auth status` / `glab auth status` (tylko sprawdzenie).

## 5. Wspólny kontekst QA
Jeśli nie ma `.agents/qa-project-context.md` — zaproponuj uruchomienie skilla `qa-project-context` teraz (Skill tool). Jeśli użytkownik woli później, zapisz to jako pierwszy wpis w `needs-you.md`.

## 6. Podsumowanie
Krótko po polsku: co założono, co jest `NIEZNANE`, i 2–3 przykładowe komendy na start:
- `/qa-bots:qa zweryfikuj dokumentację z inbox/spec.pdf`
- `/qa-bots:qa feature JIRA-123`
- `/qa-bots:home`
