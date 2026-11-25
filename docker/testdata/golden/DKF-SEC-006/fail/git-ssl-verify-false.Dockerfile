FROM python:3.12.4-slim-bookworm
RUN git -c http.sslVerify=false clone https://example.com/x.git
