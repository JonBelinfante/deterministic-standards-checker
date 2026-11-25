FROM python:3.12.4-slim-bookworm
RUN SECRET_KEY_BASE_DUMMY=1 rails assets:precompile
