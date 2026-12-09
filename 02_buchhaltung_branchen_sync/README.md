# Paket 02: Buchhaltung und Branchen-Sync

## Zweck

Belege aus HERO, pds SHK oder orderbird werden normalisiert und idempotent als
Entwurf nach Lexware Office oder sevdesk übertragen. Kein automatisches
Festschreiben, keine stillen Doppelbuchungen.

## Leistungsumfang

- Branchen-Adapter für HERO, pds SHK und orderbird
- Buchhaltungs-Adapter für Lexware Office und sevdesk
- Kanonischer SHA-256-Idempotenzschlüssel pro Quelle, externer ID und Ziel
- Strenge Mandantentrennung gegen Cross-Tenant-Datenlecks
- Steuersatz-Whitelist für Lexware: 0, 5, 7, 16, 19 Prozent
- Rate-Limiter für Lexware mit maximal 2 Requests pro Sekunde
- sevdesk-Entwurf fest auf Status 50, kein `enshrine`
- Sperre für `finalize_requested` ohne Freigabe-Token
- Injection-Erkennung vor jeder Übertragung
- Audit-Eintrag mit Quelle, Ziel und Hash

## Eingabe

JSON gemäß `schemas/input_schema.json` mit `source_system`, `target_system`,
externer ID, Belegnummer, Datum, Partei, Summen und Positionen.

## Ausgabe

- `DRAFT_ONLY`: Entwurf wurde im Zielsystem vorbereitet.
- `APPROVAL_REQUIRED`: Festschreibung angefordert, aber kein Freigabe-Token.
- `QUARANTINE`: Cross-Tenant, falsche Währung, ungültiger Steuersatz,
  Rechenfehler oder Injection.
- `IDEMPOTENT_SKIP`: unveränderter Beleg wurde bereits übertragen.
- `SAFE_MODE_BLOCKED`: Mandant ist gesperrt.

## Test

```bash
python3 02_buchhaltung_branchen_sync/src/workflow.py \
  --input 02_buchhaltung_branchen_sync/fixtures/sample_input.json \
  --config configs/client.example.json
```

Abgedeckte Fälle: HERO nach Lexware, Wiederholung ohne Änderung,
Finalize ohne Token, unzulässiger Steuersatz, Cross-Tenant, Injection.

## Abnahmekriterien

1. HERO-Beleg wird als Lexware-Entwurf vorbereitet.
2. Zweiter identischer Lauf endet mit `IDEMPOTENT_SKIP`.
3. `finalize_requested` ohne Token endet mit `APPROVAL_REQUIRED`.
4. Steuersatz 20 Prozent endet bei Lexware mit `QUARANTINE`.
5. Fremder Mandant endet mit `QUARANTINE` und `CROSS_TENANT_VIOLATION`.
6. Kein Aufruf setzt `finalize=true`, `enshrine` oder Status 1000.

## Grenzen

- Die exakten Lexware- und sevdesk-Feldnamen sind mit
  `[ZU_PRÜFEN_IN_BRUNO_SANDBOX]` markiert und werden erst mit einem
  Kundenzugang final verifiziert.
- pds SHK und orderbird benötigen Partner- oder Vertragszugang. Bis dahin
  laufen sie als markierter Dry-Run-Adapter.
- Ändert sich ein bereits übertragener Beleg, entsteht ein neuer Entwurf. Ein
  Update des vorhandenen Zielbelegs ist als Zusatzleistung vorgesehen.
- Keine Migration von Altdaten. Kein Betrieb eines eigenen Buchhaltungssystems.

## Benötigte Zugänge im Produktivbetrieb

- Lexware Office Public API im Tarif XL oder sevdesk Buchhaltung Pro
- API-Token und bei Lexware der Webhook-Key
- HERO GraphQL-Token, pds- oder orderbird-Partnerzugang je nach Quelle
- 1Password-Tresor pro Mandant
