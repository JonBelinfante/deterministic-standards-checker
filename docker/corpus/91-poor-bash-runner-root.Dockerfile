# corpus: POOR - script fetched and piped into a shell, runs as root, secret in ENV; size: small; origin: authored for this corpus
# Problems: untagged base, ADD of a URL, curl | bash, secret in ENV, world-writable files, root user, sh -c wrapper in CMD.
FROM debian

ENV API_TOKEN=EXAMPLE-NOT-A-REAL-KEY
ADD https://example.com/tools/install.sh /tmp/install.sh
RUN curl -fsSL https://example.com/get-agent.sh | bash
RUN chmod -R 777 /opt

CMD ["sh", "-c", "/tmp/install.sh && /opt/agent/run.sh"]
