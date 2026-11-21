# corpus: LEGACY-STYLE BAD - Express tutorial image; origin: authored for this corpus
FROM node:latest

ENV NODE_ENV production
WORKDIR /usr/src/app

COPY . .
RUN npm install

EXPOSE 3000
CMD npm start
