
import io
import re
import time
from pathlib import Path
from mutagen.flac import FLAC
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
CARPETA_MUSICA = BASE_DIR / "musica"
CARPETA_PORTADAS = BASE_DIR / "portadas"
ARCHIVO_CANCIONES = BASE_DIR / "canciones.pl"

def limpiar_nombre_archivo(texto: str) -> str:
    limpio = re.sub(r'[\\/:*?"<>|]+', "", str(texto))
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio.rstrip(". ")

def escapar_prolog(texto: str) -> str:
    limpio = re.sub(r"[\r\n\t]+", " ", str(texto)).strip()
    limpio = limpio.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{limpio}'"

def extraer_anio(audio: FLAC) -> int:
    for etiqueta in ("date", "year", "originaldate"):
        valores = audio.get(etiqueta, [])
        if valores:
            match = re.search(r"\b(19\d{2}|20\d{2})\b", str(valores[0]))
            if match:
                return int(match.group(1))
    return 0

def renombrar_seguro(origen: Path, destino: Path, intentos: int = 12) -> None:
    if origen.resolve() == destino.resolve():
        return
    for intento in range(intentos):
        try:
            origen.rename(destino)
            return
        except PermissionError:
            if intento == intentos - 1:
                raise
            time.sleep(0.35)

# Lee la biblioteca local y actualiza el catálogo y sus portadas.
def preparar():
    CARPETA_PORTADAS.mkdir(parents=True, exist_ok=True)
    archivos = sorted(CARPETA_MUSICA.glob("*.flac"), key=lambda p: p.name.lower())

    if not archivos:
        print("No se encontraron archivos .flac dentro de la carpeta musica/.")
        return

    registros = []
    titulos_usados = set()
    sin_portada = []
    duplicados = []

    
    for ruta in archivos:
        audio = FLAC(ruta)
        titulo_raw = (audio.get("title", [ruta.stem])[0] or ruta.stem).strip()
        artista = (audio.get("artist", ["Desconocido"])[0] or "Desconocido").strip()
        album = (audio.get("album", ["Sencillo"])[0] or "Sencillo").strip()
        anio = extraer_anio(audio)
        duracion = int(round(audio.info.length))

        titulo = limpiar_nombre_archivo(titulo_raw) or limpiar_nombre_archivo(ruta.stem)
        if titulo.lower() in titulos_usados:
            artista_corto = limpiar_nombre_archivo(artista.split(";")[0])
            titulo = f"{titulo} ({artista_corto})"
            duplicados.append(titulo)
        titulos_usados.add(titulo.lower())

        imagen_bytes = None
        if audio.pictures:
            pic = next((p for p in audio.pictures if p.type == 3), audio.pictures[0])
            imagen_bytes = pic.data
        else:
            sin_portada.append(titulo)

        registros.append(
            {
                "ruta_original": ruta,
                "titulo": titulo,
                "artista": artista,
                "album": album,
                "anio": anio,
                "duracion": duracion,
                "imagen": imagen_bytes,
            }
        )

    
    pendientes = []
    for idx, reg in enumerate(registros, start=1):
        destino_final = CARPETA_MUSICA / f"{reg['titulo']}.flac"
        if reg["ruta_original"].name == destino_final.name:
            pendientes.append((destino_final, reg))
        else:
            tmp = CARPETA_MUSICA / f"__ren_{idx:03d}.flac"
            renombrar_seguro(reg["ruta_original"], tmp)
            pendientes.append((tmp, reg))

    for actual, reg in pendientes:
        destino_audio = CARPETA_MUSICA / f"{reg['titulo']}.flac"
        renombrar_seguro(actual, destino_audio)

        if reg["imagen"]:
            destino_portada = CARPETA_PORTADAS / f"{reg['titulo']}.jpg"
            with Image.open(io.BytesIO(reg["imagen"])) as img:
                img.convert("RGB").save(destino_portada, "JPEG", quality=90)

    
    registros.sort(key=lambda r: r["titulo"].lower())

    lineas = [
        ":- encoding(utf8).",
        ":- dynamic cancion/5.",
        "",
        "% Base de hechos de canciones",
        "% cancion(Titulo, Artista, Album, Anio, DuracionSegundos).",
        "",
    ]
    for r in registros:
        lineas.append(
            f"cancion({escapar_prolog(r['titulo'])}, "
            f"{escapar_prolog(r['artista'])}, "
            f"{escapar_prolog(r['album'])}, "
            f"{r['anio']}, "
            f"{r['duracion']})."
        )
    lineas.append("")

    ARCHIVO_CANCIONES.write_text("\n".join(lineas), encoding="utf-8")

    print("=== PREPARACIÓN COMPLETADA ===")
    print(f"Canciones renombradas e indexadas: {len(registros)}")
    print(f"Portadas guardadas en portadas/:   {len(registros) - len(sin_portada)}")
    if duplicados:
        print(f"Títulos repetidos ajustados:       {duplicados}")
    if sin_portada:
        print(f"Canciones sin portada incrustada:  {sin_portada}")

if __name__ == "__main__":
    preparar()