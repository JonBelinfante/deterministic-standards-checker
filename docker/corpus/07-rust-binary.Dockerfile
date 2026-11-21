# syntax=docker/dockerfile:1
# corpus: Rust binary with a dependency-caching layer, slim runtime; size: medium; origin: authored for this corpus
FROM rust:1.79.0-slim-bookworm AS build

WORKDIR /usr/src/ingest
COPY Cargo.toml Cargo.lock ./
RUN mkdir src \
 && echo 'fn main() {}' > src/main.rs \
 && cargo build --release --locked \
 && rm -rf src

COPY src ./src
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    touch src/main.rs \
 && cargo build --release --locked


FROM debian:bookworm-20240612-slim AS runtime

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --no-create-home ingest

COPY --from=build /usr/src/ingest/target/release/ingest /usr/local/bin/ingest

USER ingest
ENTRYPOINT ["/usr/local/bin/ingest"]
