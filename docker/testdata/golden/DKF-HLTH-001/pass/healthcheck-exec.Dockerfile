FROM python:3.12.4-slim-bookworm
HEALTHCHECK CMD ["curl", "-f", "http://localhost:8080/ready"]
