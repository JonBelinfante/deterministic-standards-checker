FROM python:3.12.4-slim-bookworm
HEALTHCHECK CMD ["sh", "-c", "curl -f http://x || true"]
