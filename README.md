# config-multiambiente

> Construir una imagen con una app Flask, configurarla con variables de entorno y entender qué es el **contexto de build**.

## El problema de negocio

Una empresa despliega su aplicación en tres entornos: desarrollo, pruebas y producción. Cada entorno tiene su propia URL de base de datos, sus credenciales y sus mensajes. El equipo construye **una imagen distinta para cada entorno**, y un viernes por la tarde la versión que llega a producción no es la misma que pasó las pruebas: alguien reconstruyó con un cambio de último minuto.

**Lo que está en juego:** incidentes en producción por diferencias entre entornos, horas de diagnóstico y pérdida de confianza en el proceso de despliegue.

**La decisión de arquitectura:** construir **un único artefacto** y cambiar solo su configuración en cada entorno. Lo que se probó es exactamente lo que se despliega.

## ¿Qué hace?

Una app web en Flask que muestra un mensaje leído de la variable de entorno `MENSAJE`. La imagen además incluye una segunda carpeta (`mi-app-2/`) con dos scripts sueltos, para practicar cómo se copian varias carpetas.

```
config-multiambiente/                 ← contexto de build (desde aquí se construye)
├── mi-app/
│   ├── Dockerfile
│   ├── app.py            # Flask en el puerto 5001
│   └── requirements.txt
└── mi-app-2/
    ├── proyecto1/mensaje.py
    └── proyecto2/mensaje2.py
```

## Cómo ejecutarlo

Desde la carpeta `config-multiambiente` (no desde `mi-app`):

```bash
docker build -f mi-app/Dockerfile -t ejemplo1 .
docker run --rm -p 5001:5001 ejemplo1
```

Abre http://localhost:5001 y verás *"Hola desde mi propia imagen"*.

Cambia el mensaje **sin reconstruir la imagen**:

```bash
docker run --rm -p 5001:5001 -e MENSAJE="Hola desde producción" ejemplo1
```

## El Dockerfile, línea a línea

```dockerfile
FROM python:3.12-slim                                  # Imagen base oficial y liviana
WORKDIR /app                                           # Directorio de trabajo dentro del contenedor
COPY mi-app/ /app/mi-app/                              # Copia la app (rutas relativas al contexto)
RUN pip install --no-cache-dir -r /app/mi-app/requirements.txt
COPY mi-app-2/ /app/mi-app-2/                          # Copia la segunda carpeta
ENV MENSAJE="Hola desde mi propia imagen"              # Valor por defecto, se puede sobrescribir
EXPOSE 5001                                            # Documenta el puerto
CMD ["python", "mi-app/app.py"]                        # Proceso que arranca el contenedor
```

## Conceptos clave

### El contexto de build

El `.` final de `docker build ... .` es el **contexto**: la carpeta que se envía a Docker para construir. Un `COPY` **solo puede ver archivos dentro del contexto**.

- `-f mi-app/Dockerfile` indica dónde está el Dockerfile.
- `.` (la carpeta `config-multiambiente`) indica qué archivos están disponibles.

Si construyes desde `mi-app/`, el build falla con `"/mi-app": not found`: dentro de ese contexto no existe ninguna carpeta `mi-app` (estás *dentro* de ella), y `mi-app-2/` queda completamente fuera. **El Dockerfile y el contexto son cosas distintas**, y confundirlas es uno de los errores más comunes.

### Variables de entorno: configuración fuera del código

`ENV` define un valor por defecto y `docker run -e` lo sobrescribe. **La misma imagen** sirve para desarrollo, pruebas y producción: solo cambia la configuración.

## La mirada del arquitecto

**Separar artefacto de configuración** es uno de los principios de las [12-Factor Apps](https://12factor.net/es/config). Una imagen que necesita reconstruirse para cambiar de entorno no es un artefacto confiable: lo que pasó las pruebas no sería lo que llega a producción.

| Decisión | Ganas | Pierdes |
|---|---|---|
| Configuración por variables de entorno | Una sola imagen para todos los entornos | Los valores sensibles no deben ir en `ENV` (quedan visibles con `docker inspect`) |
| Configuración horneada en la imagen | Simplicidad | Una imagen por entorno; más builds y más riesgo |
| Contexto de build amplio (`config-multiambiente/`) | Acceso a varias carpetas | Se envía más al daemon; hace falta un `.dockerignore` para no copiar de más |

> **Detalle a observar:** `COPY mi-app/` también copia el propio `Dockerfile` dentro de la imagen (compruébalo con `docker run --rm ejemplo1 find /app`). No es grave, pero un `.dockerignore` lo evitaría.

## Para practicar

1. Construye desde la carpeta equivocada (`cd mi-app && docker build .`) y lee el error. ¿Qué te dice sobre el contexto?
2. Ejecuta uno de los scripts sueltos sin cambiar la imagen: `docker run --rm ejemplo1 python mi-app-2/proyecto1/mensaje.py`. ¿Qué hace el argumento final con el `CMD`?
3. Crea un `.dockerignore` en `config-multiambiente/` que excluya `**/Dockerfile` y verifica que ya no aparece dentro de `/app`.
4. Pregunta de arquitectura: ¿cómo pasarías a este contenedor una contraseña de base de datos sin que quede expuesta en la imagen ni en `docker inspect`? (Pistas: secretos del orquestador, gestores como Vault o AWS Secrets Manager, archivos montados.)
