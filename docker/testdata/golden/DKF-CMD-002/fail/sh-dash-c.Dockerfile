FROM python:3.12.4-slim-bookworm
CMD ["sh", "-c", "python app.py"]
USER app
