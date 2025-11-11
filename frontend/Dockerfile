FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json ./

RUN npm ci

COPY . .

RUN npm run build

EXPOSE 4200

CMD ["npx", "serve", "-s", "dist/frontend/browser", "-l", "4200"]