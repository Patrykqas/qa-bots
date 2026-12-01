# QA Bots — zespół botów QA w Claude Code

Plugin Claude Code wzorowany na [Orca Bots](https://orca.dev/bots): stali, wyspecjalizowani „boty” z rolą, pamięcią, kolejką **Czeka na Ciebie**, historią uruchomień i ekranem **Home** — tylko że do pracy testera. Boty piszą po polsku (kod i nazwy testów po angielsku) i korzystają z zainstalowanych skilli QA (`test-planning`, `test-case-management`, `playwright-automation`, `exploratory-testing`, …), zamiast je dublować — patrz [Wymagania](#wymagania).

## Zespół

| Bot | Skrót | Co robi | Wynik |
|---|---|---|---|
| **QA Lead** | `/qa-bots:qa` | przyjmuje zadanie, wybiera bota/pipeline, zadaje pytania z kolejki, pilnuje runów | podsumowanie + linki |
| Recenzent dokumentacji | `/qa-bots:docs-review` | niejasności, sprzeczności, brakujące AC, testowalność, ryzyka | `raport-dokumentacji.md`, `pytania.md` |
| Planista | `/qa-bots:plan` | plan testów z analizą ryzyka i podziałem manual/auto | `plan-testow.md`, `zadania.json` |
| Autor scenariuszy manualnych | `/qa-bots:manual` | przypadki testowe, chartery, macierz pokrycia | `scenariusze.md`, CSV/XLSX pod TCM, `traceability.md` |
| Architekt Playwright | `/qa-bots:pw-setup` | config, projekty, środowiska, auth, fixtures, POM, CI | kod na gałęzi `qa-bots/*`, `raport-konfiguracji.md` |
| Autor testów automatycznych | `/qa-bots:auto` | scenariusze auto + kod Playwright/Appium/Maestro, uruchomienie do zielonego | kod na gałęzi, `raport-automatyzacji.md` |
| Wykonawca | `/qa-bots:run` | suita testów albo test z wybranym skillem (eksploracja, a11y, wydajność, security, UX vs dokumentacja, mobile…) | `raport-wykonania.md`, `znaleziska.json`, dowody |
| Triage i raporty | `/qa-bots:triage` | flaky vs realny błąd, zgłoszenia, raport z testów, gotowość do wydania | `triage.md`, `bledy.md`, `raport-z-testow.md` |

Pipeline'y: `/qa-bots:qa feature <ticket|plik>` (recenzja → pytania → plan → manuale → automaty → wykonanie → raport), `/qa-bots:qa regresja`, `/qa-bots:qa nowy-projekt`.

## Instalacja

1. Sklonuj repo w dowolne miejsce:
   ```
   git clone <adres repo> qa-bots
   ```
2. W Claude Code (aplikacja lub terminal) dodaj je jako lokalny marketplace i zainstaluj plugin — podaj pełną ścieżkę do sklonowanego folderu:
   ```
   /plugin marketplace add <ścieżka>/qa-bots
   /plugin install qa-bots@qa-bots-local
   ```
3. Sprawdź, których skilli QA brakuje: `python <ścieżka>/qa-bots/scripts/check_skills.py`.

Aktualizacja po `git pull`: `/plugin marketplace update qa-bots-local`, potem `/reload-plugins` (albo nowa sesja).

## Wymagania

- Claude Code z obsługą pluginów, Python 3.10+, Node.js + Playwright w projektach z testami automatycznymi; `openpyxl` tylko do eksportu XLSX.
- **Skille QA** — boty wczytują je narzędziem Skill. Nie są częścią tego repo; zainstaluj je w `~/.claude/skills/` (dla siebie) albo w `.claude/skills/` projektu (dla całego zespołu). Bez nich boty działają na własnych instrukcjach, tylko płycej, a Wykonawca nie uruchomi testu wymagającego brakującego skilla. Listę per bot wypisuje `scripts/check_skills.py`:

| Bot | Skille |
|---|---|
| Recenzent | `risk-based-testing`, `test-case-management`, `shift-left-testing` |
| Planista | `test-planning`, `test-strategy`, `risk-based-testing`, `test-environments` |
| Autor scenariuszy | `test-case-management`, `exploratory-testing` |
| Architekt PW | `playwright-automation`, `ci-cd-integration`, `test-environments`, `test-data-management`, `api-testing` |
| Autor testów | `ai-test-generation`, `playwright-automation`, `api-testing`, `mobile-testing`, `test-reliability`, `selector-drift-recovery` |
| Wykonawca | `exploratory-testing`, `agentic-browser-testing`, `accessibility-testing`, `performance-testing`, `security-testing`, `visual-testing`, `cross-browser-testing`, `contract-testing`, `payment-testing`, `email-testing`, `mobile-testing`, `mobile-load-testing`, `web-ux-doc-audit`, `mobile-exploratory-testing`, `mobile-factory-settings-testing` |
| Triage | `ai-bug-triage`, `bug-reproduction`, `release-readiness`, `qa-report-humanizer`, `qa-metrics` |
| QA Lead | `qa-do`, `qa-project-context` |

## Dostosowanie botów

Dwa poziomy — wybierz najwęższy, który wystarczy:

**Per projekt (bez zmian w pluginie)** — w `.qa-bots/` testowanego projektu:
- `config.md` — źródła wymagań, środowiska, TCM, katalog testów, konto testowe (bez haseł);
- `bots/<bot>/MEMORY.md` — konwencje i decyzje dla konkretnego bota (np. „przypadki zawsze z priorytetem P1–P3”, „selektory tylko `data-testid`”); boty czytają ją na starcie i same dopisują wnioski;
- `templates/` — szablony raportów, planu, scenariuszy i bug reportów.

**Zachowanie bota (zmiana w pluginie)** — edytuj swój klon:
- `agents/<bot>.md` — rola, metoda pracy, format wyników, zabronione narzędzia (`disallowedTools`), model. Sekcji „Kontrakt bota” nie usuwaj — na niej opierają się kolejka pytań, historia runów i widok na żywo;
- `skills/qa/SKILL.md` — routing QA Leada i pipeline'y;
- `skills/qa-init/templates/` — domyślne szablony dla nowych projektów.

Przy częstych zmianach uruchamiaj Claude Code z `claude --plugin-dir <ścieżka>/qa-bots` — plugin wczytuje się wtedy prosto z folderu, a zmiany łapie `/reload-plugins`. Swoje modyfikacje trzymaj na osobnej gałęzi albo w forku, żeby łatwo pobierać aktualizacje.

## Start w projekcie

1. Otwórz sesję w folderze testowanego projektu (repo aplikacji, repo testów albo zwykły folder na dokumenty).
2. `/qa-bots:qa-init` — zakłada `.qa-bots/` i pyta o typ aplikacji, środowiska, źródła wymagań, TCM i katalog testów.
3. Wrzuć dokumenty do `.qa-bots/inbox/` (PDF, DOCX, XLSX, MD, OpenAPI) albo podaj ticket/stronę.
4. Przykłady:
   - `/qa-bots:qa zweryfikuj dokumentację inbox/specyfikacja-koszyka.pdf`
   - `/qa-bots:qa feature PROJ-123`
   - `/qa-bots:manual na podstawie ostatniego planu, eksport do TestRail`
   - `/qa-bots:pw-setup e2e/ web+api, ci github`
   - `/qa-bots:auto TC-001..TC-010`
   - `/qa-bots:run accessibility-testing https://staging.example.com/checkout`
   - `/qa-bots:run regresja @smoke na staging`
   - `/qa-bots:triage ostatni run regresji`
   - `/qa-bots:qa status` · `/qa-bots:home`

## Biuro na żywo

`/qa-bots:live` otwiera obok rozmowy pixel-artowe biuro: każdy bot siedzi przy swoim biurku, a QA Lead koordynuje.

- **Pracuje** — pisze na klawiaturze, monitor przewija kod, nad głową dymek z bieżącym krokiem, pod biurkiem pasek postępu.
- **Czeka na Ciebie** — podnosi rękę z wykrzyknikiem, monitor miga na bursztynowo, pytanie wisi na tablicy korkowej.
- **Gotowe** — krótka radość i zielony ptaszek na monitorze; **błąd** — czerwony monitor; **wolne** — drzemka „zzz”.
- Przy przejściu do kolejnego etapu pipeline'u kartka przelatuje z biurka na biurko; na górze tor etapów.
- Z boku: tablica „Czeka na Ciebie”, dziennik kroków na żywo, liczniki runów.

Działa lokalnie (`scripts/live_server.py`, tylko odczyt, 127.0.0.1, Server-Sent Events). Dane z kroków, które boty zgłaszają przez `scripts/progress.py`. `/qa-bots:live demo` odgrywa przykładowy pipeline bez projektu.

## Jak to działa (Orca → QA Bots)

| Orca | Tutaj |
|---|---|
| bot z rolą i „soul” | subagent w `agents/<bot>.md` |
| pamięć `MEMORY.md` | `.qa-bots/bots/<bot>/MEMORY.md` w projekcie |
| Needs you | `.qa-bots/needs-you.md` — subagenci nie mogą pytać, więc zapisują pytania; QA Lead zadaje je przy następnym `/qa-bots:qa` |
| historia runów | `.qa-bots/runs/<data>-<bot>-<slug>/run.json` + artefakty |
| Home | `/qa-bots:home` → `.qa-bots/home.html` jako prywatny Artifact |
| automatyzacje | zaplanowane zadania Claude (patrz niżej) |
| workers w worktree | boty automatyzacji pracują na gałęzi `qa-bots/<run>`, bez push/PR bez Twojej zgody |
| uprawnienia | Recenzent, Planista i Triage nie mają `Edit`; nikt nie tworzy zgłoszeń, komentarzy, importów do TCM ani PR bez zgody |

Struktura w projekcie:
```
.qa-bots/
  config.md        źródła, środowiska, TCM, katalog testów (bez haseł)
  needs-you.md     kolejka pytań
  inbox/           dokumenty wejściowe
  templates/       szablony raportów (możesz je dostosować)
  bots/<bot>/MEMORY.md
  runs/<id>/       run.json + wyniki
  home.html, index.json
```

## Integracje

- **Pliki lokalne** — `inbox/`, czytane skillami `pdf`/`docx`/`xlsx`.
- **Jira / Confluence** — podłącz konektor Atlassian (MCP) w Claude; boty tylko czytają, a zgłoszenia/komentarze tworzą po Twojej zgodzie.
- **GitHub / GitLab** — przez zalogowane `gh` / `glab` (PR-y, logi CI, issues).
- **TCM** — `scripts/export_cases.py` generuje CSV/XLSX dla TestRail, Xray, Zephyr Scale, Qase (lub ogólny); import przez API tylko za zgodą (payloady wg skilla `test-case-management`).

## Harmonogramy (odpowiednik automatyzacji Orca)

Przykładowe zaplanowane zadania (utworzysz je, prosząc Claude: „utwórz zaplanowane zadanie…”). Sesja musi być w folderze projektu.

- **Dni robocze 8:00 — nowe tickety do QA:** „/qa-bots:qa zweryfikuj dokumentację wszystkich ticketów z JQL `status = 'Ready for QA' AND updated >= -1d`; pytania zapisz w kolejce”.
- **Noc — regresja:** „/qa-bots:qa regresja @regression na staging, potem triage i raport”.
- **Piątek 15:00 — podsumowanie tygodnia:** „/qa-bots:triage raport z runów z tego tygodnia” + `/qa-bots:home`.

Zadania bez człowieka nie odpowiadają na pytania — wszystko, co wymaga decyzji, ląduje w `needs-you.md`.

## Skrypty

```
python scripts/new_run.py .qa-bots <bot> <slug> "<zadanie>"     # nowy run
python scripts/run_index.py .qa-bots --summary                    # status
python scripts/build_home.py .qa-bots                             # home.html
python scripts/progress.py <run> "krok" --pct 40                  # zgłoszenie kroku (robią to boty)
python scripts/live_server.py .qa-bots --port 8765                # biuro na żywo
python scripts/export_cases.py <run>/scenariusze.md --format testrail --xlsx
python scripts/check_skills.py                                    # których skilli QA brakuje
```
