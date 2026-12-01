---
name: live
description: "Widok na żywo zespołu QA Bots — pixel-artowe biuro, w którym każdy bot siedzi przy swoim biurku i na bieżąco pokazuje, co robi (dymki z krokami, paski postępu, podniesiona ręka przy pytaniu do Ciebie, kartki przekazywane między etapami pipeline'u), plus tablica „Czeka na Ciebie” i dziennik. Użyj przy /qa-bots:live, „pokaż biuro botów”, „chcę widzieć, co robią boty”, „podgląd na żywo”, „wizualizacja pracy agentów”."
argument-hint: "[demo] [--port 8765]"
---

# QA Bots — biuro na żywo

1. Tryb:
   - `$ARGUMENTS` zawiera `demo` → symulacja pipeline'u, bez danych projektu (do pokazania komuś, jak to działa).
   - inaczej → dane z `.qa-bots/` bieżącego projektu. Jeśli go nie ma, zaproponuj `/qa-bots:qa-init` albo tryb demo.
2. Uruchom serwer **w tle** (Bash z `run_in_background: true`), port 8765 albo z `$ARGUMENTS`:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/live_server.py" .qa-bots --port 8765
   ```
   Gdy port jest zajęty (błąd bind / „address already in use”), spróbuj 8766, 8767. W trybie demo bez `.qa-bots/` otwórz po prostu plik `${CLAUDE_PLUGIN_ROOT}/live/office.html` (sam przełączy się w demo).
3. Otwórz w panelu przeglądarki (`preview_start` z `url`): `http://127.0.0.1:<port>/` (demo: dopisz `?demo`). Jeśli panelu nie ma, podaj użytkownikowi adres do otwarcia w przeglądarce.
4. Powiedz w 2 zdaniach, co widać, i że widok odświeża się sam, gdy boty pracują (`/qa-bots:qa ...` w tej lub innej sesji w tym projekcie).

Serwer tylko czyta pliki i nasłuchuje wyłącznie na 127.0.0.1. Zatrzymanie: zakończ zadanie w tle albo zamknij sesję.

Skąd biorą się dane: boty po każdym kroku wołają `scripts/progress.py` (zapis do `<run>/events.jsonl` i `run.json.progress`), stan i pytania pochodzą z `run.json` oraz `needs-you.md`.
