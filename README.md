# malt-kmu-workflows

**Geschäftsproblem:** n8n-Workflows leben oft nur auf einem Server — ohne Versionierung, ohne Bruno-Gates und ohne klare Paketlogik für wiederholbare KMU-Einführungen.

**Lösung:** **Exportierte, nummerierte Workflow-Pakete** (Malt-Chassis) mit dokumentierter Kette: Config → HMAC → preflight-guard → Runner — importierbar in jedes Mandanten-Template.

## Architektur

```mermaid
flowchart TB
  P01[Paket 01 Intake] --> PG[preflight-guard]
  PG --> WR[workflow-runner]
  WR --> SQL[(pain_radar)]
  BR[Bruno Local-CI] --> SQL
```

## DSGVO / GoBD · Zeit & Kosten

- **DSGVO:** Webhook-Pfade nur mit Signatur und Sanitizer; keine Secrets in JSON-Exports.
- **GoBD:** Human-in-the-Loop-Freigaben in SQL dokumentierbar (`ops.document_drafts`).
- **Nutzen:** Wiederholbare Mandanten-Rollouts — gleiche fünf Pakete statt Neuentwicklung pro Kunde.

## Import

Repository als n8n-Import oder über das [client-project-template](https://github.com/TimoGoetz1988/client-project-template) (`02_workflows/n8n/`).

Keine Kundendaten in diesem Repo.
