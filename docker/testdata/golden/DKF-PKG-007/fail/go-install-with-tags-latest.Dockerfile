FROM golang:1.22.4-alpine3.20
RUN go install -tags netgo github.com/example/tool@latest
