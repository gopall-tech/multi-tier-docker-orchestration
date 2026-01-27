# Frontend Dockerfile - Basic version
# Will be optimized with multi-stage build in later commit

FROM node:20-alpine

# Set working directory
WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy application code
COPY . .

# Build the application
RUN npm run build

# Expose port
EXPOSE 3000

# Start development server
CMD ["npm", "start"]
