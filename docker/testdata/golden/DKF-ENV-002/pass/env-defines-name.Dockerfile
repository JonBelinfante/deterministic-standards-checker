ARG V=1
FROM python:3.12.4-slim-bookworm
ENV V=2
RUN echo ${V}
