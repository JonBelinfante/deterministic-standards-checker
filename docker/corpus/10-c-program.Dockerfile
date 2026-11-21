# corpus: C program built with make, runtime without a compiler; size: small; origin: authored for this corpus
FROM gcc:13.3.0-bookworm AS build

WORKDIR /src
COPY Makefile ./
COPY src/ ./src/
RUN make release


FROM debian:bookworm-20240612-slim

COPY --from=build /src/build/collectd /usr/local/bin/collectd

RUN useradd --system --uid 10001 --no-create-home collectd
USER collectd
ENTRYPOINT ["/usr/local/bin/collectd"]
