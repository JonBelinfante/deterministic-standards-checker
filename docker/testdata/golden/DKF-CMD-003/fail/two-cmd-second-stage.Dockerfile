FROM python:3.12.4-slim-bookworm AS build
CMD ["a"]
FROM python:3.12.4-slim-bookworm
CMD ["b"]
CMD ["c"]
USER app
