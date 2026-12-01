# Scenariusze testowe — {{TYTUŁ}}

- Run: `{{RUN_ID}}` · Data: {{DATA}}
- Podstawa: (wymagania / plan testów)

<!--
Format każdego przypadku jest parsowany przez export_cases.py — trzymaj się go:
- nagłówek "## TC-XXX: tytuł"
- pola w liście "- **Pole:** wartość"
- kroki w tabeli | # | Krok | Oczekiwany wynik |
-->

## TC-001: Tytuł zaczynający się od czasownika i warunku
- **Wymaganie:** R-01
- **Priorytet:** Wysoki
- **Typ:** Funkcjonalny / Negatywny / Brzegowy / UI / API / Mobile
- **Kandydat do automatyzacji:** Tak / Nie (dlaczego)
- **Warunki wstępne:** Użytkownik `tester01` (rola: klient) jest zalogowany, koszyk pusty
- **Dane testowe:** produkt `SKU-123`, ilość `2`

| # | Krok | Oczekiwany wynik |
|---|---|---|
| 1 | Otwórz stronę produktu `SKU-123` | Widoczna cena `49,99 zł` i przycisk „Dodaj do koszyka” |
| 2 | Kliknij „Dodaj do koszyka” | Licznik koszyka pokazuje `1` |
