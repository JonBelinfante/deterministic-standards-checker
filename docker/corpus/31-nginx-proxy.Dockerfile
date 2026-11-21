# corpus: nginx reverse proxy with its own configuration; size: small; origin: authored for this corpus
FROM nginxinc/nginx-unprivileged:1.27.0-alpine

COPY nginx.conf /etc/nginx/nginx.conf
COPY conf.d/ /etc/nginx/conf.d/

USER nginx
EXPOSE 8080 8443
STOPSIGNAL SIGQUIT
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD ["wget", "--quiet", "--spider", "http://127.0.0.1:8080/nginx-health"]
