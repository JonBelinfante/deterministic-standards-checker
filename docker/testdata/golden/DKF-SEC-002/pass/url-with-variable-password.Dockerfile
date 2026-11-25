FROM python:3.12.4-slim-bookworm
RUN git clone https://deploy:${TOKEN}@github.com/example/lib.git /opt/lib
