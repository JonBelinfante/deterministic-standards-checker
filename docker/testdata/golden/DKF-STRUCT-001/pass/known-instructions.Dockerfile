FROM python:3.12.4-slim-bookworm
ARG A=1
ENV K=v
RUN echo hi
USER app
CMD ["app"]
