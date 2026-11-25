FROM python:3.12.4-slim-bookworm
USER app
RUN echo hi
USER root
