FROM python:3.12.4-slim-bookworm
RUN mysql -phunter2 -e 'select 1'
