# corpus: Redis with a configuration file baked in; size: small; origin: authored for this corpus
FROM redis:7.2.5-alpine

COPY --chown=redis:redis redis.conf /usr/local/etc/redis/redis.conf

USER redis
EXPOSE 6379
HEALTHCHECK --interval=10s --timeout=3s --retries=5 CMD ["redis-cli", "ping"]
CMD ["redis-server", "/usr/local/etc/redis/redis.conf"]
