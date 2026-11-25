ARG V=1
FROM python:3.12.4-slim-bookworm AS a
ARG V
RUN echo $V
FROM python:3.12.4-slim-bookworm
ARG V
RUN echo $V
