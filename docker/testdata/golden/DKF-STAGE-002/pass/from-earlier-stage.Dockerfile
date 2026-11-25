FROM python:3.12.4-slim-bookworm AS one
FROM python:3.12.4-slim-bookworm AS two
FROM python:3.12.4-slim-bookworm
COPY --from=one /a /a
COPY --from=two /b /b
USER app
