FROM python:3.12.4-slim-bookworm
ONBUILD run echo hi
USER app
