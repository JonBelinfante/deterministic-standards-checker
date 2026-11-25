FROM python:3.12.4-slim-bookworm
RUN make && sudo make install
