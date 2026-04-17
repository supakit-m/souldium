# Stage 1: Build stage
FROM node:lts-alpine as build-stage
WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps
COPY . .
RUN npm run build

# Stage 2: Production stage (ใช้ Nginx เหมือนที่เราเทสในเครื่องแล้วรันผ่าน)
FROM nginx:stable-alpine as production-stage
COPY --from=build-stage /app/dist /usr/share/nginx/html
# อย่าลืม Copy nginx.conf เข้าไปด้วยถ้าคุณมีการตั้งค่า Proxy ไว้
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]