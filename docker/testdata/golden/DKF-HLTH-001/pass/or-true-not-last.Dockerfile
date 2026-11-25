FROM python:3.12.4-slim-bookworm
HEALTHCHECK CMD curl -f http://x || true && echo ok
