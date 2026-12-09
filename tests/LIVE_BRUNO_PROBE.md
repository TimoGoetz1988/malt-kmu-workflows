# Live-Prüfung der Bruno-Anbindung

Datum: 08.12.2026
Bru CLI: 2.15.1
Zweck: Prüfen, ob Workflow 05 einen echten Bruno-Lauf startet und die
Rohberichte anschließend sicher entfernt.
## Aufbau

- Lokale Bruno-Collection mit einer GET-Anfrage gegen einen lokalen HTTP-Server
- Antwortkörper mit E-Mail-Adresse und Authorization-Feld
- Aufruf über `_run_bruno_collection(..., execute_live=True)`

## Ergebnis

- Exit-Code 0, Bedeutung `ALL_PASSED`
- Rohberichte entstanden nur im temporären Verzeichnis und wurden nach dem Lauf
  gelöscht. Im Zielordner lag danach ausschließlich `bruno-summary.json`
- Die Zusammenfassung enthielt Zähler, Request-Metadaten, Status und Laufzeit
- Assertion- und Testergebnisse bleiben erhalten, Antwort-Bodies nicht
- Die E-Mail-Adresse aus dem Antwortkörper erschien nicht in der Zusammenfassung
- Query-Strings wurden als `[QUERY_REDACTED]` maskiert

## Wichtiger Befund

Bru CLI 2.15.1 unterstützt `--reporter-skip-all-headers`, aber nicht
`--reporter-skip-body`. Ein Aufruf mit diesem Flag endet mit
`Unknown arguments: reporter-skip-body` und Exit-Code 1.

Deshalb schreibt Workflow 05 die Bruno-Rohberichte in ein temporäres
Verzeichnis, baut daraus eine redigierte Zusammenfassung und löscht die
Rohdaten. Damit gelangen weder Header noch Antwortkörper in den dauerhaften
Report, und ein Absturz hinterlässt keine Rohdatei im Outbox-Ordner.

## Nicht geprüft

- Echte Kunden-Collections mit Produktiv-Endpunkten
- Verhalten bei sehr großen Antwortkörpern
- Bruno-Versionen vor 2.15.1
