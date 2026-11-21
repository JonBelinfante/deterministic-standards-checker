# corpus: FAIL (STAGE) derived from 04-go-static: single stage, so the compiler and sources ship in the runtime image; size: small; origin: authored for this corpus
FROM golang:1.22.4-alpine3.20

WORKDIR /src
COPY . .
RUN go build -o /server ./cmd/server

EXPOSE 8080
CMD ["/server"]
