# corpus: C++ service built with CMake and Ninja, shared libraries carried over; size: medium; origin: authored for this corpus
FROM ubuntu:24.04 AS build

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential \
      cmake \
      ninja-build \
      libboost-system1.83-dev \
      libssl-dev \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /src
COPY CMakeLists.txt ./
COPY include/ ./include/
COPY src/ ./src/

RUN cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
 && cmake --build build --parallel \
 && cmake --install build --prefix /opt/gateway


FROM ubuntu:24.04 AS runtime

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends libboost-system1.83.0 libssl3t64 \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --no-create-home gateway

COPY --from=build /opt/gateway /opt/gateway

USER gateway
EXPOSE 9090
ENTRYPOINT ["/opt/gateway/bin/gateway"]
CMD ["--config", "/etc/gateway/gateway.conf"]
