# Fünf Festpreis-Angebote für Malt

Stand: 08.12.2026. Alle Preise sind Festpreise in Euro, netto, ohne Umsatzsteuer
falls keine USt-IdNr. vorliegt. Keine Stundenabrechnung, keine Nachberechnung
innerhalb des beschriebenen Umfangs.

## Übersicht

| Nr. | Paket | Festpreis | Dauer | Für wen |
|---|---|---|---|---|
| 01 | E-Rechnung Validator und Quarantäne | 2.400 € | 5 bis 7 Werktage | Handwerk und KMU mit vielen Eingangsrechnungen |
| 02 | Buchhaltung und Branchen-Sync | 3.900 € | 8 bis 10 Werktage | Betriebe mit HERO, pds SHK oder orderbird |
| 03 | Rechnungs-Freigabe und 3-Wege-Abgleich | 3.400 € | 7 bis 9 Werktage | Einkauf und Bauleitung mit Bestellungen |
| 04 | Mahnwesen und Skonto-Guard | 2.400 € | 5 bis 7 Werktage | Betriebe mit offenen Posten und Skontofristen |
| 05 | Audit-, Compliance- und Bruno-Watcher | 1.400 € | 3 bis 4 Werktage | Betriebe mit GoBD- und API-Anforderungen |
| | **Stack, alle fünf Pakete** | **10.900 €** | **15 bis 20 Werktage** | **Gesamtlösung mit einem Ansprechpartner** |

Einzelpreise summiert: 13.500 €. Der Stack spart 2.600 € gegenüber dem Einzelkauf.

## Gemeinsame Regeln

- **Festpreis:** Der Preis gilt für den beschriebenen Umfang. Zwei
  Korrekturschleifen sind enthalten.
- **Start:** Nach Auftragsklärung und Übergabe der Testdaten.
- **Zahlung:** 50 Prozent bei Start, 50 Prozent nach Abnahme.
- **Abnahme:** Anhand der aufgeführten Kriterien, mit Testprotokoll.
- **Betrieb optional:** 290 € pro Monat für Monitoring, kleine Anpassungen und
  zwei Supportstunden. Kein Muss.
- **Zusatzadapter:** 900 € pro weiterem Zielsystem oder weiterer Quelle.
- **Weiterer Mandant:** 600 € pro weiterer Konfiguration.
- **Vor-Ort-Termin:** 800 € pro Tag plus Reisekosten, optional.
- **Sprache:** Deutsch. Dokumentation und Übergabe auf Deutsch.
- **Ort:** Remote. Testdaten und Zugänge werden über einen freigegebenen Kanal
  übergeben.

## Was in allen Paketen gilt

1. **Erst prüfen, dann handeln.** Jede Entscheidung ist deterministisch
   nachvollziehbar. KI ist nicht der Gatekeeper.
2. **Nur Entwürfe.** Die Pakete erzeugen `DRAFT_ONLY` oder
   `APPROVAL_REQUIRED`, niemals eine Zahlung, Festschreibung oder Mahnung.
3. **Quarantäne statt stiller Fehler.** Auffällige Vorgänge werden gesperrt und
   mit Grund und Artefakt abgelegt.
4. **Mandantentrennung.** Jeder Vorgang trägt eine Mandanten-ID. Fremde Daten
   führen zur Sperre.
5. **Audit-Protokoll.** Jede Aktion wird mit Hash-Kette protokolliert.
6. **Keine erfundenen Zahlen.** Es gibt keine ROI-Versprechen ohne Messung. Die
   Entlastung wird nach dem Pilot mit den tatsächlichen Werten bewertet.

---

# Paket 01: E-Rechnung Validator und Quarantäne

**Festpreis: 2.400 € · Dauer: 5 bis 7 Werktage**

## Problem

Eingehende XRechnung- und ZUGFeRD-Belege sind formal oft fehlerhaft. IBANs
ändern sich, Summen passen nicht, Positionen widersprechen dem Kopf. Die
Buchhaltung merkt es spät, die Zahlung läuft trotzdem, die Korrektur kostet
Zeit. Doppelte Belege kommen zusätzlich vor.

## Leistungsumfang

- Prüfung von XRechnung-XML, ZUGFeRD-PDF und strukturiertem JSON
- Kopf- und Positionssummen mit exakter Dezimalrechnung
- IBAN-Prüfziffer und Abgleich gegen bekannte Lieferanten-IBAN
- Sperre bei IBAN-Wechsel, Summenfehler, falscher Währung und Dublette
- Erkennung von Prompt- und Payload-Injection in Texten
- Quarantäne-Ordner mit Grund, Hash und Belegreferenz
- Audit-Protokoll mit verketteten Hashes
- Einrichtung für einen Mandanten und einen Eingangsweg
- Dokumentation und Testprotokoll

## Ablauf

1. **Klären:** Belegformate, Eingangsweg, bekannte Lieferanten, Schwellenwerte.
2. **Konfigurieren:** Mandant, Toleranzen, Lieferantenstamm, Quarantäne-Regeln.
3. **Testen:** Fünf Testfälle, darunter gültig, Summenfehler, IBAN-Wechsel,
   Injection und Dublette.
4. **Übergeben:** Einweisung, Dokumentation, Abnahmeprotokoll.

## Abnahmekriterien

- Gültiger Beleg wird als Entwurf bereitgestellt.
- Summenfehler und IBAN-Wechsel landen in Quarantäne.
- Injection wird erkannt und gesperrt.
- Derselbe Beleg wird beim zweiten Lauf als Dublette erkannt.
- Kein Lauf löst eine Zahlung aus.

## Nicht enthalten

- Vollständige XSD- und Schematron-Zertifizierung. Als Zusatz möglich.
- Anbindung an ein Mailpostfach oder DMS. Als Zusatz möglich.
- Steuerliche Bewertung der Belege.
- Migration alter Belege.

## Voraussetzungen

- Beleg-Beispiele in ausreichender Zahl, anonymisiert oder mit Freigabe.
- Benennung eines fachlichen Ansprechpartners.
- Eine Entscheidung, wohin Quarantäne-Meldungen gehen.

---

# Paket 02: Buchhaltung und Branchen-Sync

**Festpreis: 3.900 € · Dauer: 8 bis 10 Werktage**

## Problem

Belege entstehen im Handwerkersystem, die Buchhaltung sitzt in Lexware oder
sevdesk. Jede Übertragung von Hand kostet Zeit und erzeugt Fehler. Doppelte
Belege, falsche Steuersätze und unbemerkte Festschreibungen sind die Folge.

## Leistungsumfang

- Adapter für eine Quelle: HERO, pds SHK oder orderbird
- Adapter für ein Ziel: Lexware Office oder sevdesk
- Normalisierung auf ein gemeinsames Belegformat
- Idempotente Übertragung, Wiederholungen erzeugen keine Dubletten
- Steuersatz-Whitelist und Rechenprüfung vor der Übergabe
- Rate-Limiter nach Vorgabe des Zielsystems
- Sperre für Festschreibung ohne Freigabe-Token
- Mandantentrennung gegen Cross-Tenant-Zugriffe
- Audit-Protokoll und Fehlerbericht
- Dokumentation, Testprotokoll und Einweisung

## Ablauf

1. **Klären:** Quelle, Ziel, Belegarten, Steuersätze, Freigabeprozess.
2. **Verbindung testen:** Zugang, Sandbox, Feldnamen, Limits.
3. **Konfigurieren:** Mapping, Idempotenz, Schwellenwerte, Freigabe-Token.
4. **Testen:** Gültiger Beleg, Wiederholung, Steuersatzfehler, Cross-Tenant,
   Festschreibung ohne Token.
5. **Übergeben:** Einweisung und Abnahmeprotokoll.

## Abnahmekriterien

- Ein Beleg aus der Quelle wird als Entwurf im Ziel vorbereitet.
- Ein zweiter identischer Lauf erzeugt keinen zweiten Beleg.
- Ein unzulässiger Steuersatz wird gesperrt.
- Festschreibung ohne Token wird blockiert.
- Ein fremder Mandant wird gesperrt.
- Kein Aufruf setzt `finalize`, `enshrine` oder Status 1000.

## Nicht enthalten

- Zweite Quelle oder zweites Ziel. Als Zusatz möglich.
- Update bereits übertragener Belege im Zielsystem. Als Zusatz möglich.
- Migration von Altdaten.
- Betrieb der Buchhaltungssoftware.
- Steuerliche Beratung.

## Voraussetzungen

- Kundenzugang zum Zielsystem, idealerweise Sandbox oder Testmandant.
- API-Token über 1Password oder einen freigegebenen Tresor.
- Zugang zur Quelle, bei pds und orderbird mit Partner- oder Vertragsstatus.
- Benennung eines fachlichen Ansprechpartners.

---

# Paket 03: Rechnungs-Freigabe und 3-Wege-Abgleich

**Festpreis: 3.400 € · Dauer: 7 bis 9 Werktage**

## Problem

Die Eingangsrechnung passt nicht zur Bestellung oder zum Lieferschein. Mengen
weichen ab, Preise steigen still, Positionen fehlen. Die Freigabe erfolgt per
Zuruf oder Mail, die Prüfung ist nicht reproduzierbar.

## Leistungsumfang

- Abgleich je Artikel über Rechnung, Bestellung und Lieferschein
- Prüfung der Lieferanten-USt-IdNr.
- Mengen-, Preis- und Datumsprüfung
- Rechenprüfung je Position
- Konfigurierbare Toleranz nach Prozent und Absolutbetrag
- Harte Sperre bei fehlender Bestellung, fehlender Lieferung oder
  Mengenüberschreitung
- Freigabepaket mit Delta, Auffälligkeiten und empfohlener Aktion
- Audit-Protokoll
- Dokumentation und Testprotokoll

## Ablauf

1. **Klären:** Datenquellen für Bestellung und Lieferschein, Toleranzen,
   Freigabeweg.
2. **Konfigurieren:** SKU-Zuordnung, Toleranzen, Sperrregeln.
3. **Testen:** Sauberer Match, Preisabweichung, Mengenüberschreitung,
   fehlende Lieferung.
4. **Übergeben:** Einweisung und Abnahmeprotokoll.

## Abnahmekriterien

- Sauberer Match ergibt `DRAFT_ONLY`.
- Preisabweichung ergibt `APPROVAL_REQUIRED`.
- Menge über Lieferschein ergibt `QUARANTINE`.
- Die Toleranz stammt aus der Konfiguration, nicht aus dem Code.
- Kein Ergebnis löst eine Zahlung aus.

## Nicht enthalten

- Automatische Artikelzuordnung aus Freitext. Als Zusatz möglich.
- Aggregation mehrerer Teillieferungen. Als Zusatz möglich.
- Automatische Stammdatenkorrektur.
- Lieferantenkommunikation.

## Voraussetzungen

- Bestell- und Lieferscheindaten als Export, API oder CSV.
- Artikelstamm mit SKU.
- Benennung eines fachlichen Ansprechpartners für Freigaben.

---

# Paket 04: Mahnwesen und Skonto-Guard

**Festpreis: 2.400 € · Dauer: 5 bis 7 Werktage**

## Problem

Skontofristen verstreichen unbemerkt. Mahnungen werden zu spät oder trotz
Reklamation verschickt. Teilzahlungen werden falsch bewertet. Jeder Vorgang
hängt an einer Person.

## Leistungsumfang

- Tägliche Bewertung offener Posten zum Stichtag
- Skonto-Erkennung bei Eingangsrechnungen inklusive Restbetrag
- Mahnvorschlag bei Ausgangsrechnungen ab 7 Tagen Überfälligkeit
- Maximale Mahnstufe aus der Konfiguration
- Harte Sperre bei offener Reklamation
- Überspringen bezahlter Vorgänge
- Berücksichtigung von Teilzahlungen
- Mindestersparnis für Skonto
- Audit-Protokoll
- Dokumentation und Testprotokoll

## Ablauf

1. **Klären:** Offene-Posten-Quelle, Skontoregeln, Mahnstufen, Reklamationsweg.
2. **Konfigurieren:** Stichtag, Schwellenwerte, Sperren.
3. **Testen:** Skontofrist, Reklamation, Überfälligkeit, Teilzahlung, Injection.
4. **Übergeben:** Einweisung und Abnahmeprotokoll.

## Abnahmekriterien

- Skonto innerhalb von 3 Tagen und über 15 EUR ergibt einen Entwurf.
- Reklamation ergibt `DISPUTE_LOCK`, keine Mahnung.
- Bezahlter Vorgang wird übersprungen.
- Mahnstufe über der Konfiguration ergibt `APPROVAL_REQUIRED`.
- Kein Mahnversand und keine SEPA-Auslösung ohne Freigabe.

## Nicht enthalten

- Versand von Mahnungen oder E-Mails.
- Verzugszinsen.
- Automatische Teilzahlungsverbuchung.
- Rechtliche Prüfung der Mahntexte.

## Voraussetzungen

- Offene-Posten-Export aus Lexware oder sevdesk.
- Skonto- und Mahnregeln schriftlich.
- Benennung eines Freigebers.

---

# Paket 05: Audit-, Compliance- und Bruno-Watcher

**Festpreis: 1.400 € · Dauer: 3 bis 4 Werktage**

## Problem

Automatisierungen laufen, aber niemand weiß, ob das Protokoll unverändert ist,
ob Secrets fehlen oder ob die API-Checks noch funktionieren. Im Schadensfall
fehlt der Nachweis.

## Leistungsumfang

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

1. **Klären:** Audit-Pfad, Secret-Tresor, Bruno-Collections.
2. **Konfigurieren:** Pfade, Umgebung, Prüfintervalle.
3. **Testen:** Intakte Kette, manipulierte Kopie, fehlende Secrets, Bruno-Simulation.
4. **Übergeben:** Einweisung und Abnahmeprotokoll.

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
- 24/7-Bereitschaft. Über die Betreuung als Zusatz möglich.
- Anbindung an ein SIEM oder Ticketsystem. Als Zusatz möglich.

## Voraussetzungen

- Leserecht auf das Audit-Log.
- 1Password-CLI und Tresor.
- Bruno-CLI und freigegebene Collections, falls der Live-Check gewünscht ist.

---

## Empfohlener Einstieg

Wer noch kein Paket gekauft hat, startet mit Paket 01. Es ist in unter zwei
Wochen live, braucht keine Kunden-API und erzeugt sofort einen sichtbaren
Nutzen: fehlerhafte Belege landen nicht mehr in der Buchhaltung.

Danach folgt Paket 02 als Verbindung zur Buchhaltung. Paket 03 und 04 bauen auf
den Daten auf. Paket 05 sichert den Betrieb und ist auch einzeln sinnvoll.

## Malt-Inseratstexte

Kurzfassungen für die Projektbeschreibung auf Malt. Jeweils Titel, Teaser,
Leistung, Preis und Dauer.

### 01 E-Rechnung Validator

**Titel:** E-Rechnung prüfen und fehlerhafte Belege automatisch isolieren

**Teaser:** Ich baue einen lokalen Prüfschritt für XRechnung- und
ZUGFeRD-Belege. Summenfehler, IBAN-Wechsel, Dubletten und Injection werden
erkannt, bevor etwas in die Buchhaltung gelangt. Ergebnis sind ausschließlich
Entwürfe und Quarantäne, keine Zahlungen.

**Leistung:** Prüfregeln, Quarantäne, Audit-Log, fünf Testfälle, Einweisung.

**Preis:** 2.400 € Festpreis. **Dauer:** 5 bis 7 Werktage.

### 02 Buchhaltung und Branchen-Sync

**Titel:** HERO, pds SHK oder orderbird idempotent mit Lexware oder sevdesk verbinden

**Teaser:** Ich verbinde Ihre Branchensoftware mit Ihrer Buchhaltung. Belege
werden normalisiert, geprüft und als Entwurf übergeben. Wiederholungen erzeugen
keine Dubletten, Festschreibungen ohne Freigabe werden blockiert.

**Leistung:** ein Quell-Adapter, ein Ziel-Adapter, Idempotenz, Steuersatz- und
Mandantenprüfung, Audit-Log, Testfälle, Einweisung.

**Preis:** 3.900 € Festpreis. **Dauer:** 8 bis 10 Werktage.

### 03 Rechnungs-Freigabe und 3-Wege-Abgleich

**Titel:** Rechnung, Bestellung und Lieferschein automatisch abgleichen

**Teaser:** Ich baue einen deterministischen 3-Wege-Abgleich. Mengen, Preise,
Daten und USt-IdNr. werden geprüft. Sie erhalten ein Freigabepaket mit Delta und
empfohlener Aktion. Keine automatische Zahlung.

**Leistung:** SKU-Abgleich, Toleranzen, Sperrregeln, Freigabepaket, Audit-Log,
Testfälle, Einweisung.

**Preis:** 3.400 € Festpreis. **Dauer:** 7 bis 9 Werktage.

### 04 Mahnwesen und Skonto-Guard

**Titel:** Skontofristen retten und Mahnwesen mit Reklamationssperre vorbereiten

**Teaser:** Ich baue eine tägliche Bewertung Ihrer offenen Posten. Skontofristen
werden sichtbar, Mahnvorschläge entstehen als Entwurf, Reklamationen sperren den
Vorgang. Kein automatischer Versand.

**Leistung:** Skonto- und Mahnlogik, Teilzahlungen, Reklamationssperre,
Audit-Log, Testfälle, Einweisung.

**Preis:** 2.400 € Festpreis. **Dauer:** 5 bis 7 Werktage.

### 05 Audit- und Compliance-Watcher

**Titel:** Audit-Hash-Kette und API-Checks überwachen

**Teaser:** Ich baue einen Watcher für Ihr Audit-Protokoll. Manipulierte
Einträge, fehlende Secrets und fehlgeschlagene Bruno-Checks werden erkannt.
Rohberichte werden nur temporär erzeugt und danach gelöscht, gespeichert wird eine redigierte
Zusammenfassung.

**Leistung:** Hash-Kettenprüfung, Secret-Status, Bruno-Sandbox-Check,
Health-Report, Testfälle, Einweisung.

**Preis:** 1.400 € Festpreis. **Dauer:** 3 bis 4 Werktage.

## Nächster Schritt

1. Paket auswählen.
2. 30 Minuten Klärung: Quellen, Ziele, Testdaten, Freigabeweg.
3. Festpreis bestätigen, Starttermin nennen.
4. Testdaten übergeben, Umsetzung starten.
