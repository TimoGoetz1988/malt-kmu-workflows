# Angebot: Rechnungs-Freigabe und 3-Wege-Abgleich

**Festpreis 3.400 € · 7 bis 9 Werktage · Remote**

## Ausgangslage

Die Eingangsrechnung passt nicht zur Bestellung oder zum Lieferschein. Mengen
weichen ab, Preise steigen still, Positionen fehlen. Die Freigabe erfolgt per
Zuruf oder Mail, die Prüfung ist nicht reproduzierbar.

## Lösung

Ein deterministischer Abgleich je Artikel über Rechnung, Bestellung und
Lieferschein. Das Ergebnis ist ein Freigabepaket mit Delta, Auffälligkeiten und
empfohlener Aktion. Keine automatische Zahlung.

## Leistungen

- Abgleich je Artikel über Rechnung, Bestellung und Lieferschein
- Prüfung der Lieferanten-USt-IdNr.
- Mengen-, Preis- und Datumsprüfung
- Rechenprüfung je Position
- Konfigurierbare Toleranz nach Prozent und Absolutbetrag
- Harte Sperre bei fehlender Bestellung, fehlender Lieferung oder
  Mengenüberschreitung
- Freigabepaket mit Delta und empfohlener Aktion
- Audit-Protokoll
- Dokumentation und Testprotokoll

## Ablauf

1. Klärung: Datenquellen für Bestellung und Lieferschein, Toleranzen,
   Freigabeweg.
2. Konfiguration: SKU-Zuordnung, Toleranzen, Sperrregeln.
3. Test: sauberer Match, Preisabweichung, Mengenüberschreitung, fehlende
   Lieferung.
4. Übergabe: Einweisung und Abnahmeprotokoll.

## Abnahmekriterien

- Sauberer Match ergibt `DRAFT_ONLY`.
- Preisabweichung ergibt `APPROVAL_REQUIRED`.
- Menge über Lieferschein ergibt `QUARANTINE`.
- Die Toleranz stammt aus der Konfiguration, nicht aus dem Code.
- Kein Ergebnis löst eine Zahlung aus.

## Nicht enthalten

- Automatische Artikelzuordnung aus Freitext, als Zusatz möglich.
- Aggregation mehrerer Teillieferungen, als Zusatz möglich.
- Automatische Stammdatenkorrektur.
- Lieferantenkommunikation.

## Voraussetzungen

- Bestell- und Lieferscheindaten als Export, API oder CSV.
- Artikelstamm mit SKU.
- Fachlicher Ansprechpartner für Freigaben.

## Preis und Rahmen

- Festpreis 3.400 € netto.
- Zwei Korrekturschleifen enthalten.
- Zahlung 50 Prozent bei Start, 50 Prozent nach Abnahme.
- Optional Betreuung: 290 € pro Monat.
