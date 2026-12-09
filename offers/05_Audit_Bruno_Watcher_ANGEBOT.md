# Angebot: Audit-, Compliance- und Bruno-Watcher

**Festpreis 1.400 € · 3 bis 4 Werktage · Remote**

## Ausgangslage

Automatisierungen laufen, aber niemand weiß, ob das Protokoll unverändert ist,
ob Secrets fehlen oder ob die API-Checks noch funktionieren. Im Schadensfall
fehlt der Nachweis.

## Lösung

Ein Watcher prüft die Hash-Kette des Audit-Protokolls, den Status der Secrets
und optional die API-Checks. Bei einem Bruch oder Fehler empfiehlt er den
Safe-Mode. Secrets werden nie ausgegeben.

## Leistungen

- Prüfung der Audit-Hash-Kette
- Erkennung manipulierter oder unterbrochener Einträge
- Statusprüfung der Secrets ohne Ausgabe der Werte
- Ablehnung unaufgelöster 1Password-Referenzen
- Optionaler Bruno-Lauf im Safe-Sandbox-Modus
- Bruno-Rohberichte entstehen nur temporär und werden nach dem Lauf gelöscht,
  gespeichert wird eine redigierte Zusammenfassung ohne Header, Query-Strings
  und Antwort-Bodies
- Health-Report mit Empfehlung `SAFE_MODE_TRIGGERED` oder `HEALTHY_OK`
- Dokumentation und Testprotokoll

## Ablauf

1. Klärung: Audit-Pfad, Secret-Tresor, Bruno-Collections.
2. Konfiguration: Pfade, Umgebung, Prüfintervalle.
3. Test: intakte Kette, manipulierte Kopie, fehlende Secrets,
   Bruno-Simulation.
4. Übergabe: Einweisung und Abnahmeprotokoll.

## Abnahmekriterien

- Intakte Kette ergibt `HEALTHY_OK`.
- Manipulierter Eintrag wird erkannt.
- Unaufgelöste 1Password-Referenz bricht kontrolliert ab.
- Bruno-Rohberichte entstehen nur temporär, werden nach dem Lauf gelöscht und
  die Zusammenfassung enthält keine Header, Query-Strings und Antwort-Bodies.
- Kein Secret-Wert erscheint im Report.

## Nicht enthalten

- Automatische Reparatur des Audit-Logs.
- Externe Zertifizierung.
- 24/7-Bereitschaft, über die Betreuung als Zusatz möglich.
- Anbindung an SIEM oder Ticketsystem, als Zusatz möglich.

## Voraussetzungen

- Leserecht auf das Audit-Log.
- 1Password-CLI und Tresor.
- Bruno-CLI und freigegebene Collections, falls der Live-Check gewünscht ist.

## Preis und Rahmen

- Festpreis 1.400 € netto.
- Zwei Korrekturschleifen enthalten.
- Zahlung 50 Prozent bei Start, 50 Prozent nach Abnahme.
- Optional Betreuung: 290 € pro Monat.
