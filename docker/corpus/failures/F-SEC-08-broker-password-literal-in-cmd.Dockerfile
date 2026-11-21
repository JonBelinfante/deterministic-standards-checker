# corpus: FAIL (SEC) derived from 33-celery-worker: `--broker-password=` literal in `CMD`; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    CELERY_BROKER_URL=redis://redis:6379/0

WORKDIR /srv/worker

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY worker/ ./worker/

RUN useradd --system --uid 10001 --no-create-home celery
USER celery

STOPSIGNAL SIGTERM
HEALTHCHECK --interval=60s --timeout=10s --start-period=30s \
  CMD ["celery", "-A", "worker.app", "inspect", "ping", "-d", "celery@%h"]
ENTRYPOINT ["celery", "-A", "worker.app"]
CMD ["worker", "--loglevel=INFO", "--broker-password=hunter2"]
