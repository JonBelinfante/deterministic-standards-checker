# syntax=docker/dockerfile:1
# corpus: Node.js service, production dependencies only, BuildKit cache mount; size: medium; origin: authored for this corpus
FROM node:20.14.0-bookworm-slim AS deps

WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci --omit=dev


FROM node:20.14.0-bookworm-slim AS runtime

ENV NODE_ENV=production
WORKDIR /app

COPY --from=deps --chown=node:node /app/node_modules ./node_modules
COPY --chown=node:node src/ ./src/
COPY --chown=node:node package.json ./

USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD ["node", "src/healthcheck.js"]
CMD ["node", "src/server.js"]
