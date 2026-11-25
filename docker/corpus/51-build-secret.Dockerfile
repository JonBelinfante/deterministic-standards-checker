# syntax=docker/dockerfile:1
# corpus: private package registry credentials passed as BuildKit secrets, never as ARG or ENV; size: medium; origin: authored for this corpus
FROM node:20.14.0-bookworm-slim AS deps

WORKDIR /app
COPY package.json package-lock.json ./

# The token is mounted for this one command only and is not stored in any layer.
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc \
    --mount=type=cache,target=/root/.npm \
    npm ci --omit=dev


FROM node:20.14.0-bookworm-slim AS runtime

ENV NODE_ENV=production
WORKDIR /app

COPY --link --from=deps --chown=1000:1000 /app/node_modules ./node_modules
COPY --link --chown=1000:1000 src/ ./src/

USER node
CMD ["node", "src/index.js"]
