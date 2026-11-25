FROM python:3.12.4-slim-bookworm
ENTRYPOINT ["/bin/sh", "-c", "python app.py"]
USER app
