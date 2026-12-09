# Paket 01: E-Rechnung Validator und Quarantäne

## Zweck

Eingehende XRechnung-XML- und ZUGFeRD-PDF-Belege werden deterministisch geprüft,
bevor sie in die Buchhaltung gelangen. Fehlerhafte, manipulierte oder doppelte
Belege werden isoliert, konforme Belege maximal als Entwurf bereitgestellt.

## Leistungsumfang

- Schema-Prüfung der Eingangsdaten gegen `schemas/input_schema.json`
- Kopf- und Positionssummen mit `Decimal`, keine Float-Rundung
- IBAN-Prüfziffer nach ISO 13616 (Mod-97)
- Abgleich gegen hinterlegte Lieferanten-IBAN, Sperre bei IBAN-Wechsel
- Erkennung von Prompt- und Payload-Injection in Bemerkungen und Positionen
- SHA-256-Deduplizierung gegen Doppelerfassung
- XML-Strukturprüfung, optional ZUGFeRD-Extraktion über `factur-x`
- Quarantäne-Artefakt mit Gründen und Warnungen
- Audit-Eintrag mit Hash-Kette

## Eingabe

JSON gemäß `schemas/input_schema.json`. Pflichtfelder: Mandant, Belegformat,
Rechnungsnummer, Datum, Lieferant, IBAN, Währung, Summen und Positionen.

## Ausgabe

- `DRAFT_ONLY`: Beleg ist rechnerisch und formal in Ordnung.
- `APPROVAL_REQUIRED`: Beleg ist in Ordnung, aber auffällig, zum Beispiel neuer
  Lieferant oder Betrag über der Auto-Entwurfsgrenze.
- `QUARANTINE`: Summenfehler, ungültige IBAN, IBAN-Wechsel, Injection, Dublette,
  falsche Währung oder XML-Fehler.

Zusätzlich entsteht ein JSON-Artefakt unter `var/drafts` oder `var/quarantine`.

## Test

```bash
python3 01_erechnung_validator_quarantaene/src/workflow.py \
  --input 01_erechnung_validator_quarantaene/fixtures/sample_input.json \
  --config configs/client.example.json
```

Abgedeckte Fälle: gültige Rechnung, Summenfehler, IBAN-Wechsel, Injection,
neuer Lieferant, Dublette, Safe-Mode.

## Abnahmekriterien

1. Gültige Rechnung endet mit `DRAFT_ONLY`.
2. Summenfehler endet mit `QUARANTINE` und Grund `HEADER_SUM_MISMATCH`.
3. Geänderte Lieferanten-IBAN endet mit `QUARANTINE` und
   `SUPPLIER_IBAN_CHANGED_GUARDRAIL`.
4. Injection endet mit `QUARANTINE` und `PAYLOAD_INJECTION_DETECTED`.
5. Derselbe Beleg wird beim zweiten Lauf als Dublette erkannt.
6. Kein Lauf erzeugt eine Zahlung oder Festschreibung.

## Grenzen

- Die inhaltliche EN-16931-Prüfung nutzt die strukturierten Felder. Eine
  vollständige XSD- und Schematron-Validierung ist als Zusatzleistung möglich.
- ZUGFeRD-Extraktion benötigt das Paket `factur-x`. Ohne Paket läuft die
  strukturierte Prüfung weiter.
- Keine steuerliche Beratung.

## Benötigte Zugänge im Produktivbetrieb

Keine Kunden-API nötig. Optional: Eingangsordner oder Mailpostfach für Belege,
KoSIT-Validator für die vertiefte XML-Prüfung.
