FROM node:22-alpine

WORKDIR /app/ui
COPY ui/package*.json ./
RUN if [ -f package.json ]; then npm install; fi
COPY ui .

EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]