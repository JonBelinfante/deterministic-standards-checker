# corpus: FAIL (SEC) derived from 36-cli-aws: `pip install --trusted-host`; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

RUN pip install --no-cache-dir --trusted-host pypi.org awscli==1.33.21

RUN useradd --create-home --uid 10001 aws
USER aws
WORKDIR /home/aws

ENTRYPOINT ["aws"]
CMD ["--version"]
