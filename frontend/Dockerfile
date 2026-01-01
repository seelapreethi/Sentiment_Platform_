FROM node:18-bullseye

WORKDIR /app

COPY package.json package-lock.json* ./

# IMPORTANT: normal install, NOT ci
RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]
