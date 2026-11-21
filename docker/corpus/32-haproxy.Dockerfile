# corpus: HAProxy load balancer with a mounted-at-build configuration; size: small; origin: authored for this corpus
FROM haproxy:2.9.9-alpine

COPY --chown=haproxy:haproxy haproxy.cfg /usr/local/etc/haproxy/haproxy.cfg

USER haproxy
EXPOSE 8080
STOPSIGNAL SIGUSR1
CMD ["haproxy", "-W", "-db", "-f", "/usr/local/etc/haproxy/haproxy.cfg"]
