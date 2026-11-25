FROM golang:1.22.4-alpine3.20
COPY go.mod go.sum ./
RUN go mod download
COPY . .
