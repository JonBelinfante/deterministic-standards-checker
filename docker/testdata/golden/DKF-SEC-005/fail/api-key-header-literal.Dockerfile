FROM python:3.12.4-slim-bookworm
RUN curl -H "X-Api-Key: abc123" https://example.com/x -o /x
