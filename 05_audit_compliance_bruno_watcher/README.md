# Paket 05: Audit-, Compliance- und Bruno-Watcher

## Zweck

Das Paket überwacht die Integrität des Audit-Protokolls, den Status der
Laufzeit-Secrets und die API-Sandbox-Checks. Bei einem Kettenbruch oder einem
fehlgeschlagenen Bruno-Check empfiehlt es den Safe-Mode.

## Leistungsumfang

- Prüfung der verketteten Audit-Hash-Kette (`prev_hash` gegen `entry_hash`)
- Erkennung manipulierter, fehlender oder unterbrochener Einträge
- Statusprüfung der benötigten Secrets ohne Ausgabe der Werte
- Ablehnung unaufgelöster `op://`-Referenzen
- Optionaler Live-Lauf der Bruno-Collections im Safe-Sandbox-Modus
- Bruno-Rohberichte entstehen nur in einem temporären Verzeichnis und werden
  nach dem Lauf gelöscht. Aufbewahrt wird eine redigierte Zusammenfassung:
  Assertion-Ergebnisse, Status und Laufzeit bleiben, Header, Request-Bodies,
  Antwort-Bodies und Query-Strings fallen weg
- Zuordnung der Bruno-Exit-Codes zu Klartextbedeutungen
- Health-Report mit Empfehlung `SAFE_MODE_TRIGGERED` oder `HEALTHY_OK`

## Eingabe

JSON gemäß `schemas/input_schema.json` mit Mandant, Bruno-Verzeichnis,
Bruno-Umgebung und dem Schalter `execute_live_cli`.

## Ausgabe

- `HEALTHY_OK`: Audit-Kette intakt und Bruno-Check ohne Fehler.
- `SAFE_MODE_TRIGGERED`: Kettenbruch, fehlende CLI, fehlendes Verzeichnis oder
  Bruno-Exit-Code ungleich 0.

Der Report enthält den Secret-Status nur als `UNSET_DRY_RUN` oder
`SET(len=...)`, niemals den Wert.

## Test

```bash
python3 05_audit_compliance_bruno_watcher/src/workflow.py \
  --input 05_audit_compliance_bruno_watcher/fixtures/sample_input.json \
  --config configs/client.example.json
```

Der Testlauf simuliert Bruno ohne CLI. Der Tamper-Test im Testharness verändert
eine Kopie des Audit-Logs und erwartet einen Kettenbruch.

## Abnahmekriterien

1. Intakte Kette endet mit `HEALTHY_OK`.
2. Manipulierter Audit-Eintrag wird als `ENTRY_HASH_TAMPERED` erkannt.
3. Unaufgelöste 1Password-Referenz führt zu einem kontrollierten Abbruch.
4. Bruno-Rohberichte entstehen nur temporär, die Zusammenfassung enthält keine
   Header, Query-Strings und Antwort-Bodies.
5. Kein Secret-Wert erscheint im Report.

## Grenzen

- Ohne installierte Bruno-CLI bleibt der Live-Check bei einem klaren
  `CLI_MISSING`-Befund.
- Bru CLI 2.15.1 kann Header unterdrücken, aber nicht die Antwort-Bodies. Der
  Watcher löst das, indem er die Rohberichte in ein temporäres Verzeichnis
  schreibt, daraus eine redigierte Zusammenfassung baut und die Rohdaten löscht.
- Der Watcher repariert nichts. Er meldet und empfiehlt Safe-Mode.
- Keine externe Zertifizierung. Die Prüfung deckt die technische Hash-Kette ab.

## Benötigte Zugänge im Produktivbetrieb

- Leserecht auf das Audit-Log
- 1Password-CLI und Tresor für den Secret-Status
- Bruno-CLI und die freigegebenen Collections
- Optional Monitoring-Kanal für den Health-Report
