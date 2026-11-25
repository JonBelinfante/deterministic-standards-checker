FROM python:3.12.4-slim-bookworm
RUN deploy --password=$DB_PASSWORD
