# syntax=docker/dockerfile:1
# corpus: multi-architecture Go build that compiles natively and cross-targets (BUILDPLATFORM, TARGETOS, TARGETARCH); size: medium; origin: authored for this corpus
FROM --platform=$BUILDPLATFORM golang:1.22.4-alpine3.20 AS build

ARG TARGETOS
ARG TARGETARCH

WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download

COPY . .
RUN CGO_ENABLED=0 GOOS="${TARGETOS}" GOARCH="${TARGETARCH}" \
    go build -trimpath -ldflags="-s -w" -o /out/agent ./cmd/agent


# The digest is a placeholder that shows the form; a real build pins the digest of the image it tested.
FROM gcr.io/distroless/static-debian12:nonroot@sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb

COPY --from=build /out/agent /agent

USER 65532:65532
ENTRYPOINT ["/agent"]
