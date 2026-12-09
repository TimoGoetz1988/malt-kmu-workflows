# Checkliste: Zugänge, APIs und Voraussetzungen

Stand: 09.12.2026 · Repo: `malt-kmu-workflows` (dieses Verzeichnis)
Grundlage: Desktop-Recherche `malt_freelance` — Inventar: `EXT_AGI/05_knowledge/80_extracted/MALT_FREELANCE_DESKTOP_INVENTAR.md`

**Status:** Fünf Festpreis-Pakete gebaut, **23/23** Tests, Container-Runner und `malt-finance`-Stack unter `EXT_AGI/01_core/stacks/malt-finance`.

**Grundregel:** Erst verkaufen, dann bauen. Demo im `dry_run` ohne Kunden-APIs.

Siehe vollständige Checkliste (Abschnitte 0–9) — inhaltlich identisch zur Desktop-Version vom 08.12.2026; Pfadaktualisierungen:

| Alt | Neu |
|-----|-----|
| `/Volumes/EXT_AGI/06_automation/malt-workflows-boilerplate/ANGEBOTE.md` | `ANGEBOTE.md` (Root dieses Repos) |
| `python3 tests/run_all.py` | `make test` oder `python3 tests/run_all.py` |
| Stufe 0 Punkt 1.7 | Git-Repo: `SYNC_GITHUB.md` |
| Stufe 4 Punkt Backup | `01_core/stacks/malt-finance/runbooks/backup-restore.md` |

**Nächste 5 Schritte:** unverändert sinnvoll — Malt-Profil, Demo `make test`, KoSIT/Mustang, Erstgespräch Paket 01.