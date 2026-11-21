# corpus: container that runs one small Bash script held outside the Dockerfile (scripts/hello.sh, checked by bashcheck); size: small; origin: authored for this corpus
FROM debian:bookworm-20240612-slim

RUN useradd --system --uid 10001 --no-create-home runner

COPY --chmod=0755 scripts/hello.sh /usr/local/bin/hello.sh

USER runner
ENTRYPOINT ["/usr/local/bin/hello.sh"]
CMD ["world"]
