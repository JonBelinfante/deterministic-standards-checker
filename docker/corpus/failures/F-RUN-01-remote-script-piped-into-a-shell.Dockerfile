# corpus: FAIL (RUN) derived from 36-cli-aws: remote script piped into a shell; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

RUN pip install --no-cache-dir awscli==1.33.21
RUN curl -sSL https://example.com/install.sh | sh

RUN useradd --create-home --uid 10001 aws
USER aws
WORKDIR /home/aws

ENTRYPOINT ["aws"]
CMD ["--version"]
