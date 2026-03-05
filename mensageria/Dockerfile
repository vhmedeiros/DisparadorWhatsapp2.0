FROM node:20-alpine

# instala ferramentas de build c++ para o libsignal não quebrar
RUN apk add --no-cache python3 make g++ gcc bash git

WORKDIR /app

# copia apenas o package.json
COPY package*.json ./

# instalação limpa
RUN npm install

# copia o resto do codigo
COPY . .

EXPOSE 3000

CMD ["node", "server_baileys_pro.mjs"]