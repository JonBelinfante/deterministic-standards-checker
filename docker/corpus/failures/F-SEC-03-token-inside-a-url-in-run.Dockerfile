# corpus: FAIL (SEC) derived from 36-cli-aws: token inside a URL in `RUN`; origin: authored for this corpus
FROM python:3.12.4-slim-bookworm

RUN pip install --no-cache-dir awscli==1.33.21
RUN git clone https://deploy:EXAMPLE-NOT-A-TOKEN@github.com/example/tools.git /opt/tools

RUN useradd --create-home --uid 10001 aws
USER aws
WORKDIR /home/aws

ENTRYPOINT ["aws"]
CMD ["--version"]
