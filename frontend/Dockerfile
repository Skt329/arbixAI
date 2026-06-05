FROM node:22-alpine

WORKDIR /app

# Install dependencies first (layer caching)
COPY package*.json .
RUN npm ci

# Copy application code
COPY . .

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host"]
