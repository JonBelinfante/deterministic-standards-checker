# syntax=docker/dockerfile:1
FROM python:3.12.4-slim-bookworm
ADD --checksum=sha256:0123456789abcdef https://example.com/x.tar /x.tar
USER app
