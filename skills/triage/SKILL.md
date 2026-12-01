---
name: triage
description: "Skrót: bot QA Triage i raporty — analiza nieudanych testów (flaky vs realny błąd), zgłoszenia błędów, deduplikacja, raport z testów i ocena gotowości do wydania. Użyj przy /qa-bots:triage."
argument-hint: "<run | wyniki CI | opis błędu> [raport|bug|release]"
---

Skrót do bota **Triage i raporty** zespołu QA Bots.

Uruchom skill `qa-bots:qa` (narzędzie Skill) z argumentem: `triage-reporter $ARGUMENTS` i postępuj według niego — QA Lead założy run, dopyta o brakujące dane, zleci pracę botowi `qa-bots:triage-reporter` i obsłuży pytania z kolejki „Czeka na Ciebie”.
