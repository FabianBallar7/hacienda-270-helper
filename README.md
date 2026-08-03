# Hacienda 270 Helper

Aplicación web sencilla para organizar por mes transacciones que no cuentan con un
comprobante electrónico validado en Costa Rica.

Además de ofrecer una utilidad concreta, el proyecto sirve como ejercicio práctico
para aprender a desarrollar y contenerizar una aplicación con Python, Streamlit y
Docker.

> **Aviso:** esta aplicación es una herramienta de organización. No envía datos al
> Ministerio de Hacienda, no realiza cálculos tributarios y no sustituye la asesoría
> de un profesional.

## Funcionalidades

- Selección de mes y año.
- Registro de identificación, nombre, categoría, monto y notas.
- Tabla de transacciones y totales por categoría.
- Exportación del periodo a CSV y Excel.
- Interfaz completamente en español.
- Imagen Docker con usuario sin privilegios y comprobación de salud.

Los registros se guardan únicamente en la sesión activa del navegador. No existe
una base de datos en esta primera versión.

En las siguientes imagenes se muestra el funcionamiento básico del app. 

![Diagrama del app parte 1](Fig1.png)
![Diagrama del app parte 2](Fig2.png)


## Objetivos de aprendizaje

Este proyecto permite practicar conceptos como:

- Creación de una interfaz web con Python y Streamlit.
- Procesamiento y exportación de datos con pandas y openpyxl.
- Construcción de una imagen mediante un `Dockerfile`.
- Ejecución de servicios con Docker Compose.
- Publicación de puertos y comprobación de salud de un contenedor.
- Ejecución de aplicaciones con un usuario sin privilegios.

## Ejecutar con Docker Compose

Necesitas tener Docker Desktop instalado y en ejecución.

```bash
docker compose up --build
```

Abre <http://localhost:8501> en el navegador. Para detener la aplicación, presiona
`Ctrl+C` y después ejecuta:

```bash
docker compose down
```

## Ejecutar con comandos Docker

Construye la imagen:

```bash
docker build -t hacienda-270-helper .
```

Inicia un contenedor y publica el puerto de Streamlit:

```bash
docker run --rm --name hacienda-270-helper -p 8501:8501 hacienda-270-helper
```

Puedes revisar su estado desde otra terminal:

```bash
docker ps
docker inspect --format='{{json .State.Health}}' hacienda-270-helper
```

## ¿Qué hace cada parte de Docker?

| Archivo o instrucción | Propósito |
| --- | --- |
| `Dockerfile` | Describe cómo construir la imagen de la aplicación. |
| `FROM python:3.12-slim` | Parte de una imagen pequeña que ya incluye Python. |
| `WORKDIR /app` | Define la carpeta de trabajo dentro del contenedor. |
| `COPY` | Copia las dependencias y el código a la imagen. |
| `RUN pip install ...` | Instala Streamlit, pandas y openpyxl. |
| `USER appuser` | Ejecuta la app sin permisos de administrador. |
| `EXPOSE 8501` | Documenta el puerto utilizado por Streamlit. |
| `HEALTHCHECK` | Permite que Docker compruebe si la web responde. |
| `CMD` | Indica el comando que inicia la aplicación. |
| `.dockerignore` | Evita copiar archivos innecesarios a la imagen. |
| `compose.yaml` | Guarda la configuración para construir e iniciar el servicio. |

## Ejecutar sin Docker

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Estructura

```text
.
├── app.py
├── compose.yaml
├── Dockerfile
├── Hacienda270Helper.md
├── README.md
└── requirements.txt
```

