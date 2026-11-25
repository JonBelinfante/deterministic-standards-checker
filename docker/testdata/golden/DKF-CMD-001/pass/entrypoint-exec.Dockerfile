FROM python:3.12.4-slim-bookworm
ENTRYPOINT ["python", "app.py"]
USER app
