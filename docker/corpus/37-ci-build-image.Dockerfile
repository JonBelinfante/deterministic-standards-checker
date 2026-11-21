# syntax=docker/dockerfile:1
# corpus: CI build image with a compiler toolchain, language runtimes and pinned tools; size: large; origin: authored for this corpus
ARG UBUNTU_VERSION=24.04

FROM ubuntu:${UBUNTU_VERSION} AS base

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential \
      ca-certificates \
      curl \
      git \
      gnupg \
      jq \
      make \
      openssh-client \
      pkg-config \
      unzip \
 && rm -rf /var/lib/apt/lists/*


FROM base AS node

ARG NODE_VERSION=20.14.0
ARG NODE_SHA256

RUN curl --fail --silent --show-error --location --output /tmp/node.tar.xz \
      "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" \
 && echo "${NODE_SHA256}  /tmp/node.tar.xz" | sha256sum --check --strict \
 && tar --extract --xz --file /tmp/node.tar.xz --directory /usr/local --strip-components=1 \
 && rm /tmp/node.tar.xz


FROM node AS ci

ARG PYTHON_VERSION=3.12
RUN apt-get update \
 && apt-get install -y --no-install-recommends "python${PYTHON_VERSION}" python3-pip python3-venv \
 && rm -rf /var/lib/apt/lists/*

COPY ci/tool-versions.txt /etc/ci/tool-versions.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    python3 -m pip install --break-system-packages --requirement /etc/ci/tool-versions.txt

RUN useradd --create-home --uid 10001 --shell /bin/bash ci
USER ci
WORKDIR /home/ci/work

LABEL org.opencontainers.image.title="ci-build" \
      org.opencontainers.image.description="Toolchain image for pipeline jobs"

CMD ["/bin/bash"]
