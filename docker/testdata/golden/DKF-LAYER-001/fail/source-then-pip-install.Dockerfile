FROM python:3.12.4-slim-bookworm
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
