# Testergebnisse

- Zeitpunkt (UTC): 2026-12-10T11:46:16.096026+00:00
- Python: 3.15.2
- Modus: Dry-Run, keine Live-APIs, keine echten Secrets
- Audit-Kette nach Lauf: valid=True, entries=19
- Ergebnis: **23/23 Prüfungen bestanden**

| Testfall | Erwartet | Erhalten | Ergebnis |
|---|---|---|---|
| 01-valide-rechnung | DRAFT_ONLY | DRAFT_ONLY | PASS |
| 01-duplikat | QUARANTINE | QUARANTINE | PASS |
| 01-summenfehler | QUARANTINE | QUARANTINE | PASS |
| 01-iban-wechsel | QUARANTINE | QUARANTINE | PASS |
| 01-injection | QUARANTINE | QUARANTINE | PASS |
| 01-neuer-lieferant | APPROVAL_REQUIRED | APPROVAL_REQUIRED | PASS |
| 01-safe-mode | SAFE_MODE_BLOCKED | SAFE_MODE_BLOCKED | PASS |
| 02-sync-hero-lexware | DRAFT_ONLY | DRAFT_ONLY | PASS |
| 02-idempotent | IDEMPOTENT_SKIP | IDEMPOTENT_SKIP | PASS |
| 02-finalize-ohne-token | APPROVAL_REQUIRED | APPROVAL_REQUIRED | PASS |
| 02-steuersatz | QUARANTINE | QUARANTINE | PASS |
| 02-cross-tenant | QUARANTINE | QUARANTINE | PASS |
| 02-injection | QUARANTINE | QUARANTINE | PASS |
| 03-sauberer-match | DRAFT_ONLY | DRAFT_ONLY | PASS |
| 03-preisabweichung | APPROVAL_REQUIRED | APPROVAL_REQUIRED | PASS |
| 03-mengenueberschreitung | QUARANTINE | QUARANTINE | PASS |
| 04-skonto-und-mahnung | DRAFT_ONLY | DRAFT_ONLY | PASS |
| 04-bezahlt-und-kein-skonto | DRAFT_ONLY | DRAFT_ONLY | PASS |
| 04-injection | QUARANTINE | QUARANTINE | PASS |
| 05-health-check | HEALTHY_OK | HEALTHY_OK | PASS |
| audit-tamper | Kette ungültig | valid=False reason=ENTRY_HASH_TAMPERED line=2 | PASS |
| op-ref-ablehnung | Fehler | Umgebungsvariable MALT_TEST_SECRET enthält noch eine unaufgelöste 1Password-Referenz. Bitte über 'op run --env-file=.env.1password -- python3 <workflow>/src/wor | PASS |
| bruno-report-redaktion | Rohbericht gelöscht, PII maskiert | Rohberichte gelöscht, Bodies/Header entfernt, Assertions erhalten | PASS |

## Hinweise

- Alle Zielsystem-Adapter liefen im Modus DRY_RUN_DRAFT.
- Es wurden keine Kunden-APIs, keine echten IBANs und keine Produktiv-Tokens verwendet.
- Der Tamper-Test verändert eine Kopie des Audit-Logs und erwartet einen Kettenbruch.
- Live-Tests gegen Lexware, sevdesk, HERO, pds und orderbird folgen erst nach Kundenfreigabe.
