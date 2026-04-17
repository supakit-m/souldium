# Stage 1: Build
FROM node:lts-alpine AS build-stage
WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps
COPY . .
RUN npm run build

# Stage 2: Production (Nginx)
FROM nginx:stable-alpine AS production-stage
# ก๊อปปี้ไฟล์ที่ build แล้วไปที่ Nginx
COPY --from=build-stage /app/dist /usr/share/nginx/html
# ก๊อปปี้ไฟล์ config ของ Nginx (เดี๋ยวเราจะสร้างในขั้นถัดไป)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]