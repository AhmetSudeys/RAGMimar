# RAGMimar web imajı: node ile derlenir, nginx ile sunulur. ARM64 ve AMD64'te çalışır.
FROM node:24-alpine AS derleme
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-fund --no-audit
COPY . .
RUN npm run build

FROM nginx:1.30-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=derleme /app/dist /usr/share/nginx/html
EXPOSE 80
