# corpus: FAIL (USER) derived from 04-go-static: `USER 0:0` (root by number); origin: authored for this corpus
FROM golang:1.22.4-alpine3.20 AS build

WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download

COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags="-s -w" -o /out/server ./cmd/server


# The digest is a placeholder that shows the form; a real build pins the digest of the image it tested.
FROM gcr.io/distroless/static-debian12:nonroot@sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb

COPY --from=build /out/server /server

USER 0:0
EXPOSE 8080
ENTRYPOINT ["/server"]
