# Angebot: E-Rechnung Validator und Quarantäne

**Festpreis 2.400 € · 5 bis 7 Werktage · Remote**

## Ausgangslage

Eingehende XRechnung- und ZUGFeRD-Belege sind häufig formal fehlerhaft:
IBANs ändern sich, Summen passen nicht, Positionen widersprechen dem Kopf.
Die Buchhaltung merkt es spät, die Zahlung läuft trotzdem. Doppelte Belege
kommen dazu.

## Lösung

Ein lokaler Prüfschritt vor der Buchhaltung. Jeder Beleg wird deterministisch
gegen Schema, Summen, IBAN und bekannte Lieferanten geprüft. Auffällige Belege
landen in Quarantäne, konforme Belege werden maximal als Entwurf bereitgestellt.

## Leistungen

- Prüfung von XRechnung-XML, ZUGFeRD-PDF und strukturiertem JSON
- Kopf- und Positionssummen mit exakter Dezimalrechnung
- IBAN-Prüfziffer und Abgleich gegen bekannte Lieferanten-IBAN
- Sperre bei IBAN-Wechsel, Summenfehler, falscher Währung und Dublette
- Erkennung von Prompt- und Payload-Injection
- Quarantäne-Ordner mit Grund, Hash und Belegreferenz
- Audit-Protokoll mit verketteten Hashes
- Einrichtung für einen Mandanten und einen Eingangsweg
- Dokumentation und Testprotokoll

## Ablauf

1. Klärung: Belegformate, Eingangsweg, bekannte Lieferanten, Schwellenwerte.
2. Konfiguration: Mandant, Toleranzen, Lieferantenstamm, Quarantäne-Regeln.
3. Test: gültig, Summenfehler, IBAN-Wechsel, Injection, Dublette.
4. Übergabe: Einweisung, Dokumentation, Abnahmeprotokoll.

## Abnahmekriterien

- Gültiger Beleg wird als Entwurf bereitgestellt.
- Summenfehler und IBAN-Wechsel landen in Quarantäne.
- Injection wird erkannt und gesperrt.
- Derselbe Beleg wird beim zweiten Lauf als Dublette erkannt.
- Kein Lauf löst eine Zahlung aus.

## Nicht enthalten

- Vollständige XSD- und Schematron-Zertifizierung, als Zusatz möglich.
- Anbindung an Mailpostfach oder DMS, als Zusatz möglich.
- Steuerliche Bewertung und Altdatenmigration.

## Voraussetzungen

- Beleg-Beispiele, anonymisiert oder mit Freigabe.
- Fachlicher Ansprechpartner.
- Ziel für Quarantäne-Meldungen.

## Preis und Rahmen

- Festpreis 2.400 € netto.
- Zwei Korrekturschleifen enthalten.
- Zahlung 50 Prozent bei Start, 50 Prozent nach Abnahme.
- Optional Betreuung: 290 € pro Monat.
