FROM python:3.12.4-slim-bookworm
CMD ["worker", "--password-file=/run/secrets/db"]
