# syntax=docker/dockerfile:1
# corpus: configuration files written with COPY here-documents (file content, not shell); size: medium; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

WORKDIR /srv/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY <<EOF /etc/app/app.ini
[server]
bind = 0.0.0.0:8000
workers = 2

[logging]
level = info
EOF

COPY <<'EOF' /etc/app/logging.json
{"version": 1, "root": {"level": "INFO", "handlers": ["console"]}}
EOF

COPY app/ ./app/

RUN useradd --system --uid 10001 --no-create-home app
USER app

EXPOSE 8000
CMD ["gunicorn", "--config", "/etc/app/app.ini", "app.main:app"]
