FROM node:20-alpine

WORKDIR /app

# Install dependencies first (this caches them so builds are faster)
COPY package.json package-lock.json ./
RUN npm install

# Copy the rest of the Next.js code
COPY . .

# Build the production React app
RUN npm run build

# Expose port 3000 and run it
EXPOSE 3000
CMD ["npm", "start"]
