# corpus: FAIL (RUN) derived from 36-cli-aws: `sudo` in `RUN`; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

RUN pip install --no-cache-dir awscli==1.33.21
RUN sudo chmod 755 /usr/local/bin/aws

RUN useradd --create-home --uid 10001 aws
USER aws
WORKDIR /home/aws

ENTRYPOINT ["aws"]
CMD ["--version"]
