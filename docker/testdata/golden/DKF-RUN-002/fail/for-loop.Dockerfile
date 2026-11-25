FROM python:3.12.4-slim-bookworm
RUN for f in a b; do echo $f; done
