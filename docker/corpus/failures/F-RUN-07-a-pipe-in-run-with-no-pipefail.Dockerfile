# corpus: FAIL (RUN) derived from 35-cli-terraform: a pipe in `RUN` with no `pipefail`; origin: authored for this corpus
FROM debian:bookworm-20240612-slim AS fetch

ARG TERRAFORM_VERSION=1.8.5
ARG TERRAFORM_SHA256

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl unzip \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp
RUN curl --fail --silent --show-error --location --output terraform.zip \
      "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" \
 && echo "${TERRAFORM_SHA256}  terraform.zip" | sha256sum --check --strict \
 && unzip terraform.zip -d /out


FROM debian:bookworm-20240612-slim AS runtime

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates git openssh-client \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --uid 10001 tf

COPY --from=fetch /out/terraform /usr/local/bin/terraform

USER tf
WORKDIR /workspace
ENTRYPOINT ["terraform"]
CMD ["version"]
