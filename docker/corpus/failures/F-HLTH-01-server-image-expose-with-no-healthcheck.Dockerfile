# corpus: FAIL (HLTH) derived from 30-spa-nginx: server image (`EXPOSE`) with no `HEALTHCHECK`; origin: authored for this corpus
FROM node:20.14.0-bookworm-slim AS build

WORKDIR /web
COPY package.json package-lock.json ./
RUN npm ci

COPY public/ ./public/
COPY src/ ./src/
RUN npm run build


FROM nginxinc/nginx-unprivileged:1.27.0-alpine AS runtime

COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY --from=build /web/dist /usr/share/nginx/html

USER nginx
EXPOSE 8080
