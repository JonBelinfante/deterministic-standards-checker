# corpus: single-page app built in Node and served by unprivileged nginx; size: medium; origin: authored for this corpus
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
HEALTHCHECK --interval=30s --timeout=3s \
  CMD ["wget", "--quiet", "--spider", "http://127.0.0.1:8080/healthz"]
