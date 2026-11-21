# syntax=docker/dockerfile:1
# corpus: a test stage that is built with --target test in CI and left out of the shipped image; size: medium; origin: authored for this corpus
#   docker build --target test .      runs the tests
#   docker build .                    builds the runtime image
FROM python:3.12.4-slim-bookworm AS base

ENV PYTHONUNBUFFERED=1
WORKDIR /srv/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt


FROM base AS test

COPY requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY app/ ./app/
COPY tests/ ./tests/
RUN --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    python -m pytest --quiet tests


FROM base AS runtime

COPY --link app/ ./app/

RUN useradd --system --uid 10001 --no-create-home app
USER app

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app.main:app"]
