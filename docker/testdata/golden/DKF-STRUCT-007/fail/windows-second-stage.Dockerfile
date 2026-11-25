FROM python:3.12.4-slim-bookworm
FROM mcr.microsoft.com/windows/servercore:ltsc2022 AS runtime
USER app
