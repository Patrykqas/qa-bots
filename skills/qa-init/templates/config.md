# Konfiguracja QA Bots — {{PROJEKT}}

> Wypełnia `/qa-bots:qa-init`. Edytuj ręcznie, gdy coś się zmieni. Boty czytają ten plik przed każdym zadaniem.
> Nieznane wartości oznaczaj `NIEZNANE` — boty nie zgadują.

## Projekt
- Nazwa: {{PROJEKT}}
- Typ aplikacji: web / mobile (Android, iOS) / API  <!-- zostaw właściwe -->
- Kontekst QA (wspólny dla skilli): `.agents/qa-project-context.md`

## Język
- Dokumenty, scenariusze, raporty: **polski**
- Kod, nazwy testów, identyfikatory: angielski

## Źródła dokumentacji / wymagań
| Źródło | Gdzie | Uwagi |
|---|---|---|
| Pliki lokalne | `.qa-bots/inbox/` | PDF, DOCX, XLSX, MD, OpenAPI |
| Jira | NIEZNANE (URL, projekt, JQL np. `status = "Ready for QA"`) | przez MCP Atlassian |
| Confluence | NIEZNANE (przestrzeń, strona) | tylko odczyt |
| Repo | NIEZNANE (GitHub/GitLab, gałąź, katalog docs) | `gh` / `glab` |
| Figma / makiety | NIEZNANE | |

## Środowiska
| Nazwa | URL / build | Logowanie | Uwagi |
|---|---|---|---|
| dev | NIEZNANE | konto testowe: NIEZNANE (nie wpisuj tu haseł — tylko gdzie je znaleźć) | |
| staging | NIEZNANE | | |
| prod | NIEZNANE | tylko odczyt, loguje się użytkownik | |

## Automatyzacja
- Repo / katalog testów: NIEZNANE (np. `e2e/`)
- Framework: Playwright (TypeScript) / Appium / Maestro
- Gałąź robocza botów: `qa-bots/<slug>` (nigdy bezpośrednio main)
- CI: NIEZNANE

## Zarządzanie testami (TCM)
- Narzędzie: NIEZNANE (TestRail / Xray / Zephyr Scale / Qase / brak → pliki MD+CSV)
- Projekt / suita: NIEZNANE

## Zgłaszanie błędów
- Gdzie: NIEZNANE (Jira projekt / GitHub Issues / tylko pliki)
- Szablon: `.qa-bots/templates/bug-report.md`
- Tworzenie zgłoszeń: **zawsze po zgodzie użytkownika na konkretne zgłoszenie**
