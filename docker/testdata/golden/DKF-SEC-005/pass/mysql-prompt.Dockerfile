FROM python:3.12.4-slim-bookworm
RUN mysql -p -e 'select 1'
