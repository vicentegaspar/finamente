FROM node:18-alpine

# Set working directory
WORKDIR /app

# Copy package files (package.json and package-lock.json)
COPY package.json package-lock.json* ./

# Install dependencies
# Use npm install to regenerate lock file if out of sync with package.json
# This handles cases where lock file is outdated (e.g., after Svelte upgrade)
RUN npm install

# Copy application code
COPY . .

# Generate .svelte-kit directory to avoid tsconfig warning
RUN npx svelte-kit sync || true

# Expose port
EXPOSE 5173

# Start development server with host binding for hot reload
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

