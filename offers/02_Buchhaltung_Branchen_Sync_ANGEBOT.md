# Angebot: Buchhaltung und Branchen-Sync

**Festpreis 3.900 € · 8 bis 10 Werktage · Remote**

## Ausgangslage

Belege entstehen im Handwerkersystem, die Buchhaltung sitzt in Lexware oder
sevdesk. Jede Übertragung von Hand kostet Zeit und erzeugt Fehler. Doppelte
Belege, falsche Steuersätze und unbemerkte Festschreibungen sind die Folge.

## Lösung

Ein idempotenter Sync zwischen einer Branchenquelle und einem Buchhaltungsziel.
Belege werden normalisiert, geprüft und ausschließlich als Entwurf übergeben.
Wiederholungen erzeugen keine Dubletten.

## Leistungen

- Adapter für eine Quelle: HERO, pds SHK oder orderbird
- Adapter für ein Ziel: Lexware Office oder sevdesk
- Normalisierung auf ein gemeinsames Belegformat
- Idempotente Übertragung mit SHA-256-Schlüssel
- Steuersatz-Whitelist und Rechenprüfung
- Rate-Limiter nach Vorgabe des Zielsystems
- Sperre für Festschreibung ohne Freigabe-Token
- Mandantentrennung gegen Cross-Tenant-Zugriffe
- Audit-Protokoll und Fehlerbericht
- Dokumentation, Testprotokoll und Einweisung

## Ablauf

1. Klärung: Quelle, Ziel, Belegarten, Steuersätze, Freigabeprozess.
2. Verbindungstest: Zugang, Sandbox, Feldnamen, Limits.
3. Konfiguration: Mapping, Idempotenz, Schwellenwerte, Freigabe-Token.
4. Test: gültiger Beleg, Wiederholung, Steuersatzfehler, Cross-Tenant,
   Festschreibung ohne Token.
5. Übergabe: Einweisung und Abnahmeprotokoll.

## Abnahmekriterien

- Ein Beleg aus der Quelle wird als Entwurf im Ziel vorbereitet.
- Ein zweiter identischer Lauf erzeugt keinen zweiten Beleg.
- Ein unzulässiger Steuersatz wird gesperrt.
- Festschreibung ohne Token wird blockiert.
- Ein fremder Mandant wird gesperrt.
- Kein Aufruf setzt `finalize`, `enshrine` oder Status 1000.

## Nicht enthalten

- Zweite Quelle oder zweites Ziel, als Zusatz möglich.
- Update bereits übertragener Belege im Zielsystem, als Zusatz möglich.
- Altdatenmigration.
- Betrieb der Buchhaltungssoftware.
- Steuerliche Beratung.

## Voraussetzungen

- Kundenzugang zum Zielsystem, idealerweise Sandbox oder Testmandant.
- API-Token über 1Password oder einen freigegebenen Tresor.
- Zugang zur Quelle, bei pds und orderbird mit Partner- oder Vertragsstatus.
- Fachlicher Ansprechpartner.

## Preis und Rahmen

- Festpreis 3.900 € netto.
- Zwei Korrekturschleifen enthalten.
- Zahlung 50 Prozent bei Start, 50 Prozent nach Abnahme.
- Optional Betreuung: 290 € pro Monat.
- Zusatzadapter: 900 € pro weiterem System.
