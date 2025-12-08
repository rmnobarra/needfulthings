# Base Node image
FROM node:22-alpine

# Set working directory
WORKDIR /app

# Copy package files first to leverage cache
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the app
COPY . .

# Expose Next.js port
EXPOSE 3000

# Start in development mode
CMD ["npm", "run", "dev"]
