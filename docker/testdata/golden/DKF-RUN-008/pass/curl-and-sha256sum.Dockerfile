FROM python:3.12.4-slim-bookworm
RUN curl -fsSLo f https://example.com/f && echo "d  f" | sha256sum --check --strict
