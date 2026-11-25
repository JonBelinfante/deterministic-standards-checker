FROM node:20.14.0-bookworm-slim
RUN npm ci --omit=dev
