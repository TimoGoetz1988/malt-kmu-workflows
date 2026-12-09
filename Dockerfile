# malt-workflow-runner — ein Image für alle fünf Python-Workflows
FROM python:3.11-slim-bookworm

RUN groupadd --gid 10001 malt \
    && useradd --uid 10001 --gid malt --create-home --shell /usr/sbin/nologin malt

WORKDIR /app

COPY requirements.txt requirements-zugferd.txt pyproject.toml README.md Makefile ./
COPY shared ./shared
COPY malt_run ./malt_run
COPY configs ./configs
COPY 01_erechnung_validator_quarantaene.json \
     02_buchhaltung_branchen_sync.json \
     03_rechnungs_freigabe_abgleich.json \
     04_mahnwesen_skonto_guard.json \
     05_audit_compliance_bruno_watcher.json ./
COPY 01_erechnung_validator_quarantaene ./01_erechnung_validator_quarantaene
COPY 02_buchhaltung_branchen_sync ./02_buchhaltung_branchen_sync
COPY 03_rechnungs_freigabe_abgleich ./03_rechnungs_freigabe_abgleich
COPY 04_mahnwesen_skonto_guard ./04_mahnwesen_skonto_guard
COPY 05_audit_compliance_bruno_watcher ./05_audit_compliance_bruno_watcher

RUN pip install --no-cache-dir -r requirements-zugferd.txt \
    && pip install --no-cache-dir -e . \
    && mkdir -p var/audit var/quarantine var/drafts var/state \
    && chown -R malt:malt /app

USER malt
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

ENTRYPOINT ["malt-run"]