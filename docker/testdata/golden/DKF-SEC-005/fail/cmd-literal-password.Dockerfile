FROM python:3.12.4-slim-bookworm
CMD ["worker", "--broker-password=hunter2"]
