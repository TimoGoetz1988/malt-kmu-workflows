# Paket 04: Mahnwesen und Skonto-Guard

## Zweck

Offene Posten werden täglich bewertet. Bei Eingangsrechnungen werden ablaufende
Skontofristen erkannt, bei Ausgangsrechnungen werden Mahnvorschläge vorbereitet.
Reklamationen sperren den Vorgang hart.

## Leistungsumfang

- Bewertung offener Posten zum Stichtag
- Skonto-Erkennung bei Eingangsrechnungen, inklusive Restbetrag nach Teilzahlung
- Mahnvorschlag bei Ausgangsrechnungen ab 7 Tagen Überfälligkeit
- Maximale Mahnstufe aus der Konfiguration, Standard 2
- Harte `DISPUTE_LOCK`-Sperre bei offener Reklamation
- Überspringen vollständig bezahlter Vorgänge, Status `paid`, `paidoff`, `1000`
- Berücksichtigung von Teilzahlungen über `gross_amount - paid_amount`
- Skonto-Mindestersparnis aus der Konfiguration, Standard 15 EUR
- Audit-Eintrag mit Stichtag und Anzahl der Entscheidungen

## Eingabe

JSON gemäß `schemas/input_schema.json` mit Stichtag, Zielsystem und Liste
offener Posten. Jeder Posten enthält Richtung, Belegnummer, Gegenpartei,
Betrag, Zahlbetrag, Fälligkeit, Status und optional Skonto- oder Mahndaten.

## Ausgabe

- `DRAFT_ONLY`: Skonto- oder Mahnentwurf wurde vorbereitet.
- `APPROVAL_REQUIRED`: Mahnstufe überschritten, manuelle Entscheidung nötig.
- `QUARANTINE`: Injection oder ungültige Eingabe.
- `LOCKED`: Reklamation, keine Aktion.
- `OK`: keine Aktion nötig, zum Beispiel bezahlt oder Skonto nicht lohnend.
- `SAFE_MODE_BLOCKED`: Mandant ist gesperrt.

## Test

```bash
python3 04_mahnwesen_skonto_guard/src/workflow.py \
  --input 04_mahnwesen_skonto_guard/fixtures/sample_input.json \
  --config configs/client.example.json
```

Abgedeckte Fälle: Skontofrist, Reklamation, überfällige Forderung, bereits
bezahlt, kein Skonto, Injection.

## Abnahmekriterien

1. Skonto innerhalb von 3 Tagen und über 15 EUR erzeugt einen Entwurf.
2. Offene Reklamation erzeugt `DISPUTE_LOCK` und keine Mahnung.
3. Bezahlter Vorgang wird übersprungen.
4. Mahnstufe über der Konfiguration erzeugt `APPROVAL_REQUIRED`.
5. Kein Mahnversand und keine SEPA-Auslösung ohne menschliche Freigabe.

## Grenzen

- Kein Versand von Mahnungen oder E-Mails.
- Keine Zinsberechnung nach Verzug.
- Keine automatische Teilzahlungsverbuchung. Die Basisversion liest den
  offenen Restbetrag, sie schreibt ihn nicht zurück.
- Keine rechtliche Prüfung der Mahntexte.

## Benötigte Zugänge im Produktivbetrieb

- Offene-Posten-Liste aus Lexware oder sevdesk
- Optional HERO oder pds SHK für Auftragsbezug
- Freigabe-Token für Mahnentwürfe
