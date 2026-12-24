#Define a imagem base
FROM python:3.12-slim

#Define o diretório de trabalho dentro do contêiner
WORKDIR /app

#Copia os arquivos de dependências e instala
#COPY origem destino
COPY pyproject.toml .
COPY src/ src/
RUN pip install .

#Inicia a aplicação
ENTRYPOINT ["deploy-platform"]