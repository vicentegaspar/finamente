FROM node:18-alpine

# Set working directory
WORKDIR /app

# Copy package files (package.json and package-lock.json)
COPY package.json package-lock.json* ./

# Install dependencies
# Use npm ci for faster, reliable, reproducible builds
# Falls back to npm install if package-lock.json doesn't exist
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

# Copy application code
COPY . .

# Expose port
EXPOSE 5173

# Start development server with host binding for hot reload
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

