# syntax=docker/dockerfile:1
# corpus: Go service with private modules fetched through a BuildKit secret (netrc), never an ARG; size: medium; origin: authored for this corpus
FROM golang:1.22.4-alpine3.20 AS build

ENV GOPRIVATE=github.com/example/* \
    GOFLAGS=-mod=readonly

RUN apk add --no-cache git

WORKDIR /src
COPY go.mod go.sum ./
RUN --mount=type=secret,id=netrc,target=/root/.netrc \
    --mount=type=cache,target=/go/pkg/mod \
    go mod download

COPY . .
RUN --mount=type=cache,target=/go/pkg/mod \
    CGO_ENABLED=0 go build -trimpath -o /out/billing ./cmd/billing


# The digest is a placeholder that shows the form; a real build pins the digest of the image it tested.
FROM gcr.io/distroless/static-debian12:nonroot@sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb

COPY --from=build /out/billing /billing

USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/billing"]
