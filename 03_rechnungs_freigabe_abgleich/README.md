# Paket 03: Rechnungs-Freigabe und 3-Wege-Abgleich

## Zweck

Eingangsrechnung, Bestellung und Lieferschein werden deterministisch
miteinander verglichen. Das Ergebnis ist ein prüfbares Freigabepaket mit
exakter Toleranzbewertung, niemals eine automatische Zahlung.

## Leistungsumfang

- Abgleich je SKU über Rechnung, Bestellung und Lieferschein
- Prüfung der Lieferanten-USt-IdNr. zwischen Rechnung und Bestellung
- Mengenprüfung gegen Bestellung und Lieferschein
- Preiserhöhungserkennung je Position
- Rechenprüfung Menge mal Einzelpreis gegen Nettosumme
- Datumsprüfung Rechnung gegen Lieferschein
- Konfigurierbare Toleranz: Prozent und Absolutbetrag, Standard
  `min(2 Prozent, 25 EUR)`
- Harte Sperre bei fehlender Bestellung, fehlender Lieferung oder
  Mengenüberschreitung
- Freigabepaket mit Deltas, Auffälligkeiten und empfohlener Aktion

## Eingabe

JSON gemäß `schemas/input_schema.json` mit den drei Blöcken `invoice`,
`purchase_order` und `delivery_note`.

## Ausgabe

- `DRAFT_ONLY`: alles innerhalb der Toleranz, keine Auffälligkeit.
- `APPROVAL_REQUIRED`: Preiserhöhung, Rechnung vor Lieferung, Rechnung unter
  Bestellwert oder Delta außerhalb der Toleranz.
- `QUARANTINE`: Lieferantenstimmen nicht überein, SKU nicht bestellt, SKU nicht
  geliefert, Menge zu hoch oder Positionsrechnung falsch.
- `SAFE_MODE_BLOCKED`: Mandant ist gesperrt.

## Test

```bash
python3 03_rechnungs_freigabe_abgleich/src/workflow.py \
  --input 03_rechnungs_freigabe_abgleich/fixtures/clean_match.json \
  --config configs/client.example.json
```

Abgedeckte Fälle: sauberer Match, Preisabweichung, Mengenüberschreitung.

## Abnahmekriterien

1. Sauberer Match endet mit `DRAFT_ONLY`.
2. Preisabweichung endet mit `APPROVAL_REQUIRED` und `UNIT_PRICE_INCREASE`.
3. Menge über Lieferschein endet mit `QUARANTINE` und
   `QUANTITY_EXCEEDS_DELIVERY_OR_PO`.
4. Toleranz wird aus der Mandantenkonfiguration gelesen, nicht hart codiert.
5. Kein Ergebnis löst eine Zahlung aus.

## Grenzen

- Der Abgleich ist SKU-basiert. Freitextpositionen ohne SKU brauchen eine
  Vorstufe zur Artikelzuordnung.
- Teillieferungen über mehrere Lieferscheine sind in der Basisversion nicht
  aggregiert. Das ist als Erweiterung vorgesehen.
- Keine automatische Korrektur von Stammdaten.

## Benötigte Zugänge im Produktivbetrieb

- Bestell- und Lieferscheindaten aus HERO, pds SHK, orderbird oder CSV
- Optional Lexware- oder sevdesk-Zugang für die spätere Entwurfsübernahme
