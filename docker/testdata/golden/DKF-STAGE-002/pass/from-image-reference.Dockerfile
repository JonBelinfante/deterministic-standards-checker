FROM python:3.12.4-slim-bookworm
COPY --from=nginx:1.27.0 /etc/nginx/nginx.conf /nginx.conf
USER app
