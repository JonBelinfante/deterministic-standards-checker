# syntax=docker/dockerfile:1
# corpus: FAIL (BASE) derived from 59-dev-and-prod-targets: `ARG` default that feeds `FROM` is `latest`; origin: authored for this corpus
ARG NODE_IMAGE=node:latest

FROM ${NODE_IMAGE} AS base

WORKDIR /app
COPY package.json package-lock.json ./


FROM base AS dev

ENV NODE_ENV=development
RUN npm ci
COPY . .

USER node
EXPOSE 3000 9229
CMD ["npm", "run", "dev"]


FROM base AS build

RUN npm ci
COPY . .
RUN npm run build && npm prune --omit=dev


FROM ${NODE_IMAGE} AS prod

ENV NODE_ENV=production
WORKDIR /app

COPY --from=build --chown=node:node /app/dist ./dist
COPY --from=build --chown=node:node /app/node_modules ./node_modules

USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s CMD ["node", "dist/healthcheck.js"]
CMD ["node", "dist/server.js"]
