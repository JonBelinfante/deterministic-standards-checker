# corpus: POOR - credentials passed as build arguments and copied in as files; size: small; origin: authored for this corpus
# Problems: untagged base, secret in ARG (kept in the image history), token in a URL, secret in ENV from ARG, .env and .git copied in, root.
FROM node

ARG NPM_TOKEN
ARG DB_PASSWORD=changeme
ENV DB_PASSWORD=$DB_PASSWORD

COPY . /app
WORKDIR /app

RUN echo "//registry.npmjs.org/:_authToken=${NPM_TOKEN}" > .npmrc && npm install && rm .npmrc
RUN git clone https://deploy:${NPM_TOKEN}@github.com/example/private-lib.git lib

CMD npm start
