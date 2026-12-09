# Angebot: Mahnwesen und Skonto-Guard

**Festpreis 2.400 € · 5 bis 7 Werktage · Remote**

## Ausgangslage

Skontofristen verstreichen unbemerkt. Mahnungen werden zu spät oder trotz
Reklamation verschickt. Teilzahlungen werden falsch bewertet. Jeder Vorgang
hängt an einer Person.

## Lösung

Eine tägliche, deterministische Bewertung offener Posten. Skontofristen werden
sichtbar, Mahnvorschläge entstehen als Entwurf, Reklamationen sperren den
Vorgang hart. Kein automatischer Versand.

## Leistungen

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

1. Klärung: Offene-Posten-Quelle, Skontoregeln, Mahnstufen, Reklamationsweg.
2. Konfiguration: Stichtag, Schwellenwerte, Sperren.
3. Test: Skontofrist, Reklamation, Überfälligkeit, Teilzahlung, Injection.
4. Übergabe: Einweisung und Abnahmeprotokoll.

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

## Preis und Rahmen

- Festpreis 2.400 € netto.
- Zwei Korrekturschleifen enthalten.
- Zahlung 50 Prozent bei Start, 50 Prozent nach Abnahme.
- Optional Betreuung: 290 € pro Monat.
