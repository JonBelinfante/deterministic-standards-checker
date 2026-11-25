FROM python:3.12.4-slim-bookworm
RUN until test -f x; do sleep 1; done
