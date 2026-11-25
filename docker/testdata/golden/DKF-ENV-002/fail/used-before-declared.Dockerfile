ARG V=1
FROM python:3.12.4-slim-bookworm
RUN echo ${V}
ARG V
