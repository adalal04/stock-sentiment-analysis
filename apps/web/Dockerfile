FROM node:20-alpine
WORKDIR /app
COPY apps/web/package.json /app/package.json
RUN npm install
COPY apps/web/src /app/src
COPY apps/web/next.config.js /app/next.config.js
COPY apps/web/tsconfig.json /app/tsconfig.json
COPY apps/web/next-env.d.ts /app/next-env.d.ts
CMD ["npm", "run", "dev"]
