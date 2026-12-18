# --- Stage 1: build the Angular app with Node ---
FROM node:22-alpine AS build
WORKDIR /app

# Install dependencies first (cached unless package files change).
COPY package*.json ./
RUN npm ci

# Copy the source and produce the production build in dist/.
COPY . .
RUN npm run build

# --- Stage 2: serve the built files with nginx ---
# Only the static output is copied over; Node and node_modules stay behind,
# so the final image is small.
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/client/browser /usr/share/nginx/html
