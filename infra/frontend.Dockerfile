FROM node:20-alpine AS builder

ARG APP_DIR

WORKDIR /workspace

COPY ${APP_DIR}/ ./
RUN npm install

RUN npm run build

FROM nginx:1.27-alpine

COPY infra/nginx/default.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /workspace/dist /usr/share/nginx/html

EXPOSE 80
