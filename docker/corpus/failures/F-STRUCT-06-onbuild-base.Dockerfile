# corpus: FAIL (STRUCT) ONBUILD base image: the instructions run in a child build, so the file does not show what happens; origin: authored for this corpus (moved from the good set, decision D7)
FROM python:3.12.4-slim-bookworm

WORKDIR /srv/app

ONBUILD COPY requirements.txt ./
ONBUILD RUN pip install --no-cache-dir -r requirements.txt
ONBUILD COPY . .

RUN useradd --system --uid 10001 --no-create-home app
USER app

CMD ["python", "-m", "app"]
