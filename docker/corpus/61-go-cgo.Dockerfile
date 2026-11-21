# corpus: Go service that needs CGO (SQLite), so the runtime needs libc and cannot be scratch or distroless static; size: medium; origin: authored for this corpus
FROM golang:1.22.4-bookworm AS build

RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc libsqlite3-dev \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download

COPY . .
RUN CGO_ENABLED=1 go build -trimpath -o /out/ledger ./cmd/ledger


FROM debian:bookworm-20240612-slim AS runtime

RUN apt-get update \
 && apt-get install -y --no-install-recommends libsqlite3-0 \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --no-create-home ledger

COPY --from=build /out/ledger /usr/local/bin/ledger

USER ledger
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/ledger"]
