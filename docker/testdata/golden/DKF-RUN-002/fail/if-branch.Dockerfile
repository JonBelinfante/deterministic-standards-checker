FROM python:3.12.4-slim-bookworm
RUN if test -f x; then echo hi; fi
