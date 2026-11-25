FROM python:3.12.4-slim-bookworm
RUN pip install --trusted-host pypi.org flask==3.0.3
