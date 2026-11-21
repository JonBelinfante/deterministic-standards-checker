# corpus: FAIL (PKG) derived from 60-go-dev: `go install` of a tool at `@latest`; origin: authored for this corpus
FROM golang:1.22.4-bookworm

ENV GOFLAGS=-buildvcs=false \
    CGO_ENABLED=0

RUN go install github.com/air-verse/air@latest \
 && go install github.com/go-delve/delve/cmd/dlv@v1.22.1

RUN useradd --create-home --uid 10001 dev \
 && mkdir -p /workspace \
 && chown dev:dev /workspace

USER dev
WORKDIR /workspace

EXPOSE 8080 2345
CMD ["air", "-c", ".air.toml"]
