# PrologFy

Reproductor de escritorio sencillo para explorar una biblioteca de audio local. La interfaz está hecha con Tkinter y la búsqueda y gestión de favoritos se implementan en Prolog.

## Requisitos

- Python 3.10 o posterior
- SWI-Prolog instalado y disponible en el sistema

Instala las dependencias de Python:

```bash
python -m pip install Pillow pygame pyswip mutagen
```

## Uso

1. Coloca tus archivos FLAC en `musica/`. Esta carpeta no se incluye en el repositorio.
2. Ejecuta `python preparar_base.py` para leer sus metadatos, generar `canciones.pl` y extraer las portadas incrustadas en `portadas/`.
3. Inicia la aplicación con `python app.py`.

`preparar_base.py` renombra los archivos usando el título de sus metadatos. Haz una copia de seguridad de tu biblioteca antes de ejecutarlo. Los archivos de audio y las portadas se mantienen en tu equipo; no los subas a GitHub salvo que tengas autorización para distribuirlos.

## Archivos principales

- `app.py`: interfaz y reproducción de audio.
- `app_docu.py`: versión ampliada de referencia de la aplicación.
- `preparar_base.py`: creación del catálogo a partir de archivos FLAC locales.
- `main.pl`, `reglas.pl`, `artistas.pl`, `canciones.pl` y `likes.pl`: consultas y datos de Prolog.

La carpeta `portadas/` también se genera localmente y se excluye del repositorio. Si no hay una portada disponible, la aplicación muestra un símbolo musical.

## Licencia y contenido

Este repositorio contiene el código de la aplicación, no archivos de audio ni imágenes de álbumes. Cada usuario es responsable de usar contenido que tenga derecho a reproducir y de respetar las licencias aplicables. Los metadatos del catálogo pueden regenerarse desde una biblioteca local con `preparar_base.py`.
