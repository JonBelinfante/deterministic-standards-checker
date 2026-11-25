FROM golang:1.22.4-alpine3.20
RUN go install github.com/go-delve/delve/cmd/dlv@latest
