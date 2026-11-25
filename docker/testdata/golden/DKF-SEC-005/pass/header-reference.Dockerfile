FROM python:3.12.4-slim-bookworm
RUN curl -H "Authorization: Bearer $TOKEN" https://example.com/x -o /x
