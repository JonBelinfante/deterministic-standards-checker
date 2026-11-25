FROM python:3.12.4-slim-bookworm
RUN wget -q https://example.com/f https://example.com/f.sig && gpg --verify f.sig f
