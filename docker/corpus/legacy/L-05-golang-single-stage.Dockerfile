# corpus: LEGACY-STYLE BAD - Go service built and run in one stage; origin: authored for this corpus
FROM golang:1.12

WORKDIR /go/src/app
COPY . .

RUN go get -d -v ./...
RUN go install -v ./...

CMD app
