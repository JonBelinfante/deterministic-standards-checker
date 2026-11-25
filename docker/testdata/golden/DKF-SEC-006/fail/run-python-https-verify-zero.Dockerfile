FROM python:3.12.4-slim-bookworm
RUN PYTHONHTTPSVERIFY=0 python app.py
