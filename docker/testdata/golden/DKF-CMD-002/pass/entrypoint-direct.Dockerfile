FROM python:3.12.4-slim-bookworm
ENTRYPOINT ["/app/start.sh"]
USER app
