# Sync: EXT_AGI ↔ GitHub `malt-kmu-workflows`

Stand: 2026-12-09

## Source of Truth

1. **Entwicklung:** Verzeichnis `/Volumes/EXT_AGI/06_automation/malt-workflows-boilerplate`
2. **Remote:** GitHub-Repository `malt-kmu-workflows` (privat empfohlen)

## Erstmaliges Anlegen des Remotes

```bash
cd /Volumes/EXT_AGI/06_automation/malt-workflows-boilerplate
git init
git add .
git commit -m "feat: malt-kmu-workflows v0.1.0 — five workflows, malt-run, CI"
# Auf GitHub leeres Repo malt-kmu-workflows anlegen, dann:
git remote add origin git@github.com:<OWNER>/malt-kmu-workflows.git
git branch -M main
git push -u origin main
```

## Release-Image (GHCR)

```bash
git tag v0.1.0
git push origin v0.1.0
```

Workflow `.github/workflows/build-push.yml` publiziert
`ghcr.io/<OWNER>/malt-kmu-workflows/malt-workflow-runner:0.1.0`.

Pin den Tag in `01_core/stacks/malt-finance/docker-compose.yml` und `versions.md`.

## Kein Doppelpflege

- Änderungen nur in diesem Ordner committen und pushen.
- Desktop `malt_freelance` bleibt Archiv; Kanon-Docs unter `EXT_AGI/05_knowledge/80_extracted/MALT_*`.
- Keine Secrets in Git (`.env.1password` nur lokal, siehe `.env.1password.example`).

## Optional: Submodule

Falls `ext-agi-library` das Repo einbinden soll:

```bash
cd /Volumes/EXT_AGI/ext-agi-library
git submodule add git@github.com:<OWNER>/malt-kmu-workflows.git 06_automation/malt-kmu-workflows
```

Dann EXT_AGI-Pfad auf Submodule zeigen lassen — nur wenn Submodule gewünscht (sonst Clone-Pfad wie oben).