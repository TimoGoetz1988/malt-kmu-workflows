# Malt KMU-Workflow-Stack

**Problemstellung (KMU):** E-Rechnung, Buchhaltungsentwürfe und Mahnlogik sollen
ohne Cloud-Zwang und ohne automatische Zahlung/Festschreibung laufen — mit klarer
Quarantäne bei Fehlern und menschlicher Freigabe dort, wo es rechtlich nötig ist.

Fünf festpreisfähige Automatisierungspakete für Handwerk und KMU im DACH-Raum.
Alle Pakete laufen lokal im Dry-Run, ohne Kunden-APIs, ohne Cloud-Zwang.

## Was hier liegt

| Paket | Zweck | Einstieg |
|---|---|---|
| `01_erechnung_validator_quarantaene` | XRechnung/ZUGFeRD vor der Buchhaltung prüfen, Fehler isolieren | `python3 01_erechnung_validator_quarantaene/src/workflow.py` |
| `02_buchhaltung_branchen_sync` | HERO, pds SHK oder orderbird als Entwurf nach Lexware/sevdesk | `python3 02_buchhaltung_branchen_sync/src/workflow.py` |
| `03_rechnungs_freigabe_abgleich` | Rechnung, Bestellung und Lieferschein abgleichen | `python3 03_rechnungs_freigabe_abgleich/src/workflow.py` |
| `04_mahnwesen_skonto_guard` | Skontofristen und Mahnvorschläge, mit Reklamationssperre | `python3 04_mahnwesen_skonto_guard/src/workflow.py` |
| `05_audit_compliance_bruno_watcher` | Audit-Hash-Kette, Secret-Status, Bruno-Sandbox-Checks | `python3 05_audit_compliance_bruno_watcher/src/workflow.py` |

## Architektur (kurz)

```mermaid
flowchart LR
  IN[Eingabe JSON] --> WG[Schema-Gate]
  WG --> WF[Workflow]
  WF --> AD[Adapter Dry-Run]
  WF --> AU[Audit-Hash]
  WF --> OUT[Status DRAFT / QUARANTINE / …]
```

## Schnellstart

```bash
cd /Volumes/EXT_AGI/06_automation/malt-workflows-boilerplate
make test
# oder: pip install -e . && python3 tests/run_all.py
```

### Manifest-Runner (`malt-run`)

```bash
pip install -e .
malt-run --manifest 01_erechnung_validator_quarantaene.json \
  --input 01_erechnung_validator_quarantaene/fixtures/sample_input.json \
  --config configs/client.example.json
```

**Exit-Codes (Monitoring):** `0` bei erwarteten Business-Status (`DRAFT_ONLY`, `QUARANTINE`, …);
`≠0` nur bei Prozessfehler oder unbekanntem Status. Optional `--fail-on-quarantine` → Exit `2`.

### Container

```bash
make docker-build
docker run --rm malt-workflow-runner:local \
  --manifest 01_erechnung_validator_quarantaene.json \
  --input 01_erechnung_validator_quarantaene/fixtures/sample_input.json \
  --config configs/client.example.json
```

Produktiv-Mandant: [`01_core/stacks/malt-finance`](../../01_core/stacks/malt-finance/) mit
persistenten Volumes und `op run`. Container-Images lokal bauen und taggen; kein
Abhängigkeit von GitHub Actions (siehe `.github/LOCAL_CI.md`).

GitHub-Sync: [`SYNC_GITHUB.md`](SYNC_GITHUB.md). Checkliste Zugänge: [`07_docs/CHECKLISTE_Zugaenge_und_APIs.md`](07_docs/CHECKLISTE_Zugaenge_und_APIs.md).

Der Testlauf nutzt eigene Testpfade unter `var/test_run`, ruft keine Live-API auf
und schreibt den Bericht nach `tests/RESULTS.md`.

Einzelnes Paket mit eigener Eingabe:

```bash
python3 01_erechnung_validator_quarantaene/src/workflow.py \
  --input 01_erechnung_validator_quarantaene/fixtures/sample_input.json \
  --config configs/client.example.json
```

## Ergebnisstatus

Jeder Workflow liefert genau einen dieser Zustände:

- `DRAFT_ONLY`: Entwurf erzeugt, keine Freigabe, keine Zahlung.
- `APPROVAL_REQUIRED`: Entwurf erzeugt, ein Mensch muss prüfen.
- `QUARANTINE`: Vorgang gesperrt, Grund und Artefakt liegen in `var/quarantine`.
- `SAFE_MODE_BLOCKED`: Mandant ist gesperrt, es passiert nichts.
- `IDEMPOTENT_SKIP`: unveränderter Vorgang wurde bereits verarbeitet.
- `HEALTHY_OK`: Audit-Kette und Sandbox-Checks sind in Ordnung.

Es gibt keinen Status, der eine Zahlung, eine Festschreibung oder einen
Mahnversand automatisch auslöst.

## Struktur

```
shared/                 Security, Schema-Gate, Audit, Config, Adapter, Secrets
configs/                Mandantenkonfiguration
01_.../src/workflow.py  Ausführbarer Workflow
01_.../schemas/         JSON-Schema für Eingaben
01_.../fixtures/        Testdaten, inklusive Fehlerfälle
tests/run_all.py        End-to-End-Test ohne Live-APIs
tests/RESULTS.md        Letzter Testergebnisbericht
offers/                 Fünf fertige Festpreis-Angebote
ANGEBOTE.md             Übersicht, Preise, Grenzen, Ablauf
```

## Secrets

Produktivbetrieb ausschließlich über 1Password-Zeiger:

```bash
op run --env-file=.env.1password -- python3 01_erechnung_validator_quarantaene/src/workflow.py
```

`.env.1password.example` zeigt das Format. Klartext-Tokens gehören nicht ins Repo.
Der Secret-Loader bricht ab, wenn noch ein `op://`-String in der Umgebung steht.

## Teststand

Letzter Lauf: 23 von 23 Prüfungen bestanden, inklusive Summenfehler,
IBAN-Wechsel, Prompt-Injection, Cross-Tenant-Zugriff, Mengenüberschreitung,
Audit-Manipulation, Bruno-Report-Redaktion und unaufgelöster
1Password-Referenz. Details: `tests/RESULTS.md`.

Die Bruno-Anbindung wurde zusätzlich live gegen eine lokale Test-Collection
geprüft. Bru CLI 2.15.1 unterstützt kein Body-Skipping im Reporter. Workflow 05
schreibt die Rohberichte deshalb nur in ein temporäres Verzeichnis, baut daraus
eine redigierte Zusammenfassung und löscht die Rohdaten. Assertions bleiben,
Header und Antwort-Bodies nicht. Details: `tests/LIVE_BRUNO_PROBE.md`.

## DSGVO / GoBD · Human-in-the-Loop

- Kein automatischer Versand, keine Zahlung, keine Festschreibung ohne Freigabe.
- PII und Secrets: nur über `op run` und Secret-Loader; Bruno-Reports werden redigiert.
- GoBD: Audit-Hash-Kette und QUARANTINE-Pfad in Paket 01/05.

## Qualitätssicherung (lokal)

```bash
/Volumes/EXT_AGI/08_ops/ci/run_malt_showcase_local.sh
/Volumes/EXT_AGI/08_ops/ci/github_lint_and_check.sh --repo malt-kmu-workflows
```

Details: [`.github/LOCAL_CI.md`](.github/LOCAL_CI.md).

## Lizenz

MIT — siehe [LICENSE](LICENSE).

## Grenzen

- Keine Live-Zertifizierung der Zielsysteme. Lexware, sevdesk, HERO, pds und
  orderbird sind als Dry-Run-Adapter mit markierten Prüfpunkten umgesetzt.
- Keine Rechts- oder Steuerberatung. E-Rechnungskonformität wird technisch
  geprüft, die steuerliche Bewertung bleibt beim Steuerberater.
- Keine automatische Zahlung, keine automatische Festschreibung, kein
  automatischer Mahnversand.