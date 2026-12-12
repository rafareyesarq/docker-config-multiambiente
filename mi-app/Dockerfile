# IMPORTANTE: este Dockerfile copia mi-app/ y mi-app-2/, por lo que el
# contexto de build debe ser la carpeta config-multiambiente (no mi-app). Desde config-multiambiente:
#   docker build -f mi-app/Dockerfile -t ejemplo1 .
#   docker run -p 5001:5001 ejemplo1
FROM python:3.12-slim

WORKDIR /app
COPY mi-app/ /app/mi-app/

RUN pip install --no-cache-dir -r /app/mi-app/requirements.txt

COPY mi-app-2/ /app/mi-app-2/

ENV MENSAJE="Hola desde mi propia imagen"
EXPOSE 5001

CMD ["python", "mi-app/app.py"]
#CMD ["python", "mi-app-2/proyecto1/mensaje.py"]
