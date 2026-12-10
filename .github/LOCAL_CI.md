# CI ohne GitHub Actions

**Lokaler Proof:**

```bash
cd /Volumes/EXT_AGI/06_automation/malt-workflows-boilerplate
./08_ops/ci/run_tests_local.sh
```

**Docker-Image lokal (statt GHCR-Workflow):**

```bash
make docker-build
```

```bash
/Volumes/EXT_AGI/08_ops/ci/github_lint_and_check.sh --repo malt-kmu-workflows
/Volumes/EXT_AGI/08_ops/ci/run_malt_showcase_local.sh
```