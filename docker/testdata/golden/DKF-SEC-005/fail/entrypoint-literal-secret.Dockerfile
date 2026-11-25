FROM python:3.12.4-slim-bookworm
ENTRYPOINT ["serve", "--secret=abc123"]
