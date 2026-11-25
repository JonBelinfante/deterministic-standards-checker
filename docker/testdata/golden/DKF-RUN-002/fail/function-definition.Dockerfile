FROM python:3.12.4-slim-bookworm
RUN f() { echo hi; } && f
