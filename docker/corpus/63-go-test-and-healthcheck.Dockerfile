# syntax=docker/dockerfile:1
# corpus: Go service with a test stage (--target test) and a scratch runtime whose health check is the binary itself; size: medium; origin: authored for this corpus
FROM golang:1.22.4-alpine3.20 AS build

WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download

COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/server ./cmd/server


FROM build AS test

RUN go vet ./... \
 && go test -race=false -count=1 ./...


FROM scratch AS runtime

COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
COPY --from=build /out/server /server

USER 65532:65532
EXPOSE 8080
# There is no shell or curl in scratch, so the server binary answers its own health check.
HEALTHCHECK --interval=30s --timeout=3s --retries=3 CMD ["/server", "healthcheck"]
ENTRYPOINT ["/server"]
