---
name: home
description: "Ekran Home zespołu QA Bots — buduje stronę z kolejką „Czeka na Ciebie”, runami w toku, stanem botów i historią uruchomień dla bieżącego projektu i pokazuje ją jako prywatny Artifact. Użyj przy /qa-bots:home, „pokaż home botów”, „co robią boty”, „historia runów QA”."
---

# QA Bots — Home

1. Jeśli nie ma `.qa-bots/` w projekcie → zaproponuj `/qa-bots:qa-init` i zakończ.
2. Zbuduj stronę:
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/build_home.py" .qa-bots
   ```
   (zapisuje `.qa-bots/home.html`; strona ma już tytuł, tokeny kolorów, tryb ciemny i układ mobilny).
3. Opublikuj `.qa-bots/home.html` narzędziem Artifact (prywatny; przy pierwszej publikacji `icon: "checklist"`). Przy kolejnych odświeżeniach publikuj **ten sam plik**, żeby link się nie zmieniał. Jeśli publikacja jest niedostępna — otwórz plik lokalnie i podaj ścieżkę.
4. W odpowiedzi: 2–3 zdania — ile pytań czeka, co jest w toku, ostatni wynik. Jeśli są otwarte pytania, zaproponuj `/qa-bots:qa`, żeby na nie odpowiedzieć.
