FROM python:3.12.4-slim-bookworm
ONBUILD RUN echo hi
USER app
