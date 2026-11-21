# corpus: FAIL (ENVARG) derived from 02-python-multistage: `ARG` used in a stage that does not declare it; origin: authored for this corpus
ARG PYTHON_VERSION=3.12.4

FROM python:${PYTHON_VERSION}-slim-bookworm AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}"

WORKDIR /build
COPY requirements.txt ./
RUN pip install -r requirements.txt


FROM python:${PYTHON_VERSION}-slim-bookworm AS runtime

LABEL org.opencontainers.image.title="orders-api" \
      org.opencontainers.image.source="https://example.com/orders-api"

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1

RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home app

COPY --from=builder /opt/venv /opt/venv
RUN echo "${PYTHON_VERSION}" > /etc/python-version
WORKDIR /srv/orders
COPY --chown=app:app src/ ./src/

USER app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-m", "src.healthcheck"]
ENTRYPOINT ["python", "-m", "src.main"]
CMD ["--port", "8080"]
