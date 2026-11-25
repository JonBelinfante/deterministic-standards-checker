FROM python:3.12.4-slim-bookworm AS build
COPY requirements.txt ./
RUN pip install -r requirements.txt
COPY . .
FROM python:3.12.4-slim-bookworm
COPY . .
RUN pip install -r requirements.txt
