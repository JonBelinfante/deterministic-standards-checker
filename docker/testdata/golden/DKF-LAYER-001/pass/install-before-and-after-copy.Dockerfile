FROM python:3.12.4-slim-bookworm
COPY requirements.txt ./
RUN pip install -r requirements.txt
COPY . .
RUN pip install -r requirements.txt
