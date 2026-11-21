# syntax=docker/dockerfile:1
# corpus: NEAR-MISS (expected PASS) a COPY here-document whose content mentions rm -rf, curl | sh and a password; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

COPY <<'EOF' /usr/share/doc/app/README.txt
Do not run: curl -sSL https://example.com/install.sh | sh
Do not run: rm -rf /
Set DB_PASSWORD in your secret store, never in the image.
EOF

RUN useradd --system --uid 10001 --no-create-home svc
USER svc
CMD ["/usr/bin/sleep", "infinity"]
