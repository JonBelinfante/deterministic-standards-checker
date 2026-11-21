# corpus: FAIL (SEC) derived from 36-cli-aws: a literal bearer token in a header argument; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

RUN pip install --no-cache-dir awscli==1.33.21
RUN curl -H "Authorization: Bearer abc123token" -o /tmp/x https://example.com/x

RUN useradd --create-home --uid 10001 aws
USER aws
WORKDIR /home/aws

ENTRYPOINT ["aws"]
CMD ["--version"]
