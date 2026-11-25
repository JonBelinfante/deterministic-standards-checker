FROM node:20.14.0-bookworm-slim
COPY . .
RUN npm ci
