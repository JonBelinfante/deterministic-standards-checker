# corpus: FAIL (CMD) derived from 34-batch-job: no `CMD` and no `ENTRYPOINT`; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

WORKDIR /job
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY jobs/ ./jobs/

RUN useradd --system --uid 10001 --no-create-home batch
USER batch

