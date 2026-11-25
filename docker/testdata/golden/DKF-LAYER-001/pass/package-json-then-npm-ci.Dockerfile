FROM node:20.14.0-bookworm-slim
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
