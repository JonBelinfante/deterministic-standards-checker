# syntax=docker/dockerfile:1
# corpus: FAIL (SEC) derived from 51-build-secret: registry token passed as `ARG` instead of a build secret; origin: authored for this corpus
FROM node:20.14.0-bookworm-slim AS deps

WORKDIR /app
COPY package.json package-lock.json ./

ARG NPM_TOKEN
RUN echo "//registry.npmjs.org/:_authToken=${NPM_TOKEN}" > /root/.npmrc && npm ci --omit=dev


FROM node:20.14.0-bookworm-slim AS runtime

ENV NODE_ENV=production
WORKDIR /app

COPY --link --from=deps --chown=node:node /app/node_modules ./node_modules
COPY --link --chown=node:node src/ ./src/

USER node
CMD ["node", "src/index.js"]
