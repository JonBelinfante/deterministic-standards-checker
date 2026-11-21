# corpus: FAIL (STRUCT) derived from 51-build-secret: BuildKit-only syntax with no `# syntax=` directive; origin: authored for this corpus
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

COPY --link --from=deps --chown=node:node /app/node_modules ./node_modules
COPY --link --chown=node:node src/ ./src/

USER node
CMD ["node", "src/index.js"]
