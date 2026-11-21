# corpus: NEAR-MISS (expected PASS) a download verified by checksum in the same RUN; origin: authored for this corpus
FROM debian:bookworm-20240612-slim AS fetch

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG TOOL_VERSION=2.4.1
ARG TOOL_SHA256

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl \
 && rm -rf /var/lib/apt/lists/*

RUN curl --fail --silent --show-error --location --output /tmp/tool.tar.gz \
      "https://example.com/tool/${TOOL_VERSION}/tool-linux-amd64.tar.gz" \
 && echo "${TOOL_SHA256}  /tmp/tool.tar.gz" | sha256sum --check --strict \
 && tar --extract --gzip --file /tmp/tool.tar.gz --directory /usr/local/bin


FROM debian:bookworm-20240612-slim
COPY --from=fetch /usr/local/bin/tool /usr/local/bin/tool
RUN useradd --system --uid 10001 --no-create-home svc
USER svc
ENTRYPOINT ["/usr/local/bin/tool"]
