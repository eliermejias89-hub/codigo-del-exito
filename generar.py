
import os
import re
import json
import asyncio
import subprocess
import urllib.request
import urllib.parse
import urllib.error
import html
from urllib.parse import urlparse
import edge_tts

os.makedirs("videos", exist_ok=True)
os.makedirs("recursos", exist_ok=True)

VOZ = "es-MX-JorgeNeural"

MENSAJE = """
No esperes a que la vida cambie por sí sola.
El éxito comienza cuando decides levantarte y luchar por tus sueños.

Cada día tienes dos opciones: buscar excusas o encontrar soluciones.
Las personas que alcanzan grandes metas no son las que nunca fracasan.
Son las que se levantan después de cada caída.

Entrena tu mente, cuida tu cuerpo y trabaja con disciplina.
Mientras otros esperan el momento perfecto, tú puedes empezar hoy.

No importa de dónde vienes. Lo que importa es hacia dónde vas.
Construye tu futuro con esfuerzo, paciencia y determinación.

Tu mayor competencia eres tú mismo.
Sé mejor que ayer. No te rindas.
El Código del Éxito comienza contigo.
"""

TEMAS = [
    "people walking street",
    "man working computer office",
    "woman working laptop",
    "business people walking",
    "construction workers",
    "team working together",
    "person walking nature",
    "athlete running",
    "worker building",
    "person climbing stairs",
    "workshop workers",
    "business meeting",
    "people exercising",
    "factory workers",
    "city walking people"
]

VIDEOS_USADOS = set()

def ejecutar(comando):
    subprocess.run(comando, check=True)

# VOZ

async def crear_voz():
    print("Creando voz masculina latina...")

    tts = edge_tts.Communicate(
        MENSAJE,
        VOZ,
        rate="-5%",
        volume="+0%"
    )

    await tts.save("recursos/voz.mp3")

# CONSULTAR WIKIMEDIA

def consultar_api(parametros):
    parametros["format"] = "json"

    url = (
        "https://commons.wikimedia.org/w/api.php?"
        + urllib.parse.urlencode(parametros)
    )

    solicitud = urllib.request.Request(
        url,
        headers={
            "User-Agent": "CodigoDelExito/3.0 (video generator)"
        }
    )

    with urllib.request.urlopen(
        solicitud, timeout=40
    ) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))

# COMPROBAR LICENCIA

def licencia_permitida(metadata):

    nombre = html.unescape(
        metadata.get("LicenseShortName", {}).get("value", "")
    )

    nombre = re.sub("<.*?>", "", nombre).lower()
    nombre = nombre.replace("-", " ").replace("_", " ")

    permitidas = [
        "public domain",
        "cc0",
        "cc by",
        "cc by sa"
    ]

    if not any(x in nombre for x in permitidas):
        return False, nombre

    prohibidas = [
        "noncommercial",
        "no derivatives",
        "cc by nc",
        "cc by nd",
        "cc by sa nc",
        "cc by sa nd"
    ]

    if any(x in nombre for x in prohibidas):
        return False, nombre

    return True, nombre

# DESCARGAR ARCHIVO DE VÍDEO

def descargar_archivo(url_video, destino):

    solicitud = urllib.request.Request(
        url_video,
        headers={
            "User-Agent": "CodigoDelExito/3.0"
        }
    )

    temporal = destino + ".tmp"
    total = 0
    limite = 100 * 1024 * 1024

    try:
        with urllib.request.urlopen(
            solicitud, timeout=120
        ) as entrada:

            with open(temporal, "wb") as archivo:

                while True:
                    bloque = entrada.read(1024 * 1024)

                    if not bloque:
                        break

                    total += len(bloque)

                    if total > limite:
                        raise RuntimeError("Vídeo demasiado grande")

                    archivo.write(bloque)

        os.replace(temporal, destino)
        return True

    except Exception as error:
        print("No se pudo descargar:", error)

        if os.path.exists(temporal):
            os.remove(temporal)

        return False

# BUSCAR VÍDEOS REALES

def buscar_video(tema, numero):

    busquedas = [
        tema + " filetype:video",
        tema
    ]

    for consulta in busquedas:

        try:
            datos = consultar_api({
                "action": "query",
                "list": "search",
                "srsearch": consulta,
                "srnamespace": 6,
                "srlimit": 50
            })

            resultados = datos.get(
                "query", {}
            ).get("search", [])

            print(
                "Resultados para",
                tema,
                ":",
                len(resultados)
            )

            for resultado in resultados:

                try:
                    pagina = consultar_api({
                        "action": "query",
                        "pageids": resultado["pageid"],
                        "prop": "imageinfo",
                        "iiprop": "url|mime|extmetadata"
                    })

                    paginas = pagina.get(
                        "query", {}
                    ).get("pages", {})

                    for p in paginas.values():

                        imagenes = p.get("imageinfo", [])

                        if not imagenes:
                            continue

                        info = imagenes[0]
                        mime = info.get("mime", "").lower()

                        if not mime.startswith("video/"):
                            continue

                        url_video = info.get("url")

                        if not url_video:
                            continue

                        if url_video in VIDEOS_USADOS:
                            continue

                        metadata = info.get(
                            "extmetadata", {}
                        )

                        permitida, licencia = licencia_permitida(
                            metadata
                        )

                        if not permitida:
                            continue

                        extensiones = {
                            "video/webm": ".webm",
                            "video/ogg": ".ogv",
                            "video/mp4": ".mp4",
                            "video/quicktime": ".mov",
                            "video/x-matroska": ".mkv"
                        }

                        extension = extensiones.get(mime)

                        if not extension:
                            extension = os.path.splitext(
                                urlparse(url_video).path
                            )[1]

                        if extension.lower() not in [
                            ".webm", ".ogv", ".mp4", ".mov", ".mkv"
                        ]:
                            extension = ".mkv"

                        destino = (
                            f"recursos/escena{numero}{extension}"
                        )

                        print("Descargando:", p.get("title"))

                        if not descargar_archivo(
                            url_video, destino
                        ):
                            continue

                        VIDEOS_USADOS.add(url_video)

                        with open(
                            "recursos/creditos.txt",
                            "a",
                            encoding="utf-8"
                        ) as creditos:

                            creditos.write(
                                f"Archivo: {p.get('title')}\n"
                                f"Licencia: {licencia}\n"
                                f"Fuente: {url_video}\n\n"
                            )

                        print("VÍDEO REAL ENCONTRADO:", tema)

                        return destino

                except Exception as error:
                    print("Error con resultado:", error)
                    continue

        except Exception as error:
            print("Error consultando Wikimedia:", error)

    return None

# BUSCAR VARIAS ESCENAS

def descargar_escenas():

    print("BUSCANDO VÍDEOS REALES PARA EL CANAL...")

    if os.path.exists("recursos/creditos.txt"):
        os.remove("recursos/creditos.txt")

    videos = []

    for tema in TEMAS:

        if len(videos) >= 8:
            break

        video = buscar_video(tema, len(videos))

        if video:
            videos.append(video)

    print("TOTAL DE VÍDEOS ENCONTRADOS:", len(videos))

    if len(videos) < 3:
        raise RuntimeError(
            "Wikimedia no proporcionó suficientes vídeos. "
            "Revisa los mensajes anteriores para ver el motivo."
        )

    return videos

# DURACIÓN DE VOZ

def obtener_duracion(ruta):

    resultado = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        ruta
    ])

    return float(resultado.decode().strip())

# SUBTÍTULOS

def dividir_frase(texto, limite=29):

    palabras = texto.split()
    lineas = []
    linea = ""

    for palabra in palabras:

        prueba = (linea + " " + palabra).strip()

        if len(prueba) > limite and linea:
            lineas.append(linea)
            linea = palabra
        else:
            linea = prueba

    if linea:
        lineas.append(linea)

    return "\n".join(lineas)

def crear_subtitulos(duracion):

    frases = re.split(
        r"(?<=[.!?])\s+",
        MENSAJE.strip()
    )

    frases = [f.strip() for f in frases if f.strip()]

    pesos = [max(1, len(f)) for f in frases]
    total = sum(pesos)
    acumulado = 0

    def reloj(segundos):

        horas = int(segundos // 3600)
        minutos = int((segundos % 3600) // 60)
        segundos_enteros = int(segundos % 60)
        milisegundos = int((segundos % 1) * 1000)

        return (
            f"{horas:02}:{minutos:02}:"
            f"{segundos_enteros:02},{milisegundos:03}"
        )

    with open(
        "videos/subtitulos.srt",
        "w",
        encoding="utf-8"
    ) as archivo:

        for numero, frase in enumerate(frases, 1):

            inicio = duracion * acumulado / total
            acumulado += pesos[numero - 1]
            final = duracion * acumulado / total

            archivo.write(
                f"{numero}\n"
                f"{reloj(inicio)} --> {reloj(final)}\n"
                f"{dividir_frase(frase)}\n\n"
            )

# MÚSICA

def crear_musica(duracion):

    sonido = (
        "0.035*(sin(2*PI*110*t)"
        "+sin(2*PI*164.81*t)*0.7"
        "+sin(2*PI*220*t)*0.5"
        "+sin(2*PI*329.63*t)*0.3)"
        "*(0.75+0.25*sin(2*PI*0.12*t))"
    )

    ejecutar([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"aevalsrc={sonido}:s=44100:d={duracion}",
        "-af",
        f"afade=t=in:d=2,afade=t=out:st={max(0, duracion-3)}:d=3",
        "-q:a", "4",
        "recursos/musica.mp3"
    ])

# CREAR VÍDEO FINAL

def crear_video():

    escenas = descargar_escenas()

    duracion = obtener_duracion("recursos/voz.mp3")
    duracion_escena = duracion / len(escenas)

    segmentos = []

    for numero, clip in enumerate(escenas):

        print("Preparando escena", numero + 1)

        segmento = f"videos/parte{numero}.mp4"

        ejecutar([
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", clip,
            "-t", str(duracion_escena),
            "-vf",
            (
                "scale=1080:1920:"
                "force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                "setsar=1,"
                "fps=30,"
                "format=yuv420p"
            ),
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "22",
            "-pix_fmt", "yuv420p",
            segmento
        ])

        segmentos.append(segmento)

    with open(
        "recursos/lista.txt",
        "w",
        encoding="utf-8"
    ) as archivo:

        for segmento in segmentos:
            archivo.write(
                "file '../" + segmento + "'\n"
            )

    ejecutar([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", "recursos/lista.txt",
        "-c", "copy",
        "recursos/video_sin_audio.mp4"
    ])

    crear_subtitulos(duracion)
    crear_musica(duracion)

    subtitulos = (
        "subtitles=videos/subtitulos.srt:"
        "force_style='"
        "FontName=DejaVu Sans,"
        "FontSize=46,"
        "Bold=1,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00101010,"
        "BorderStyle=1,"
        "Outline=4,"
        "Shadow=2,"
        "Alignment=2,"
        "MarginL=90,"
        "MarginR=90,"
        "MarginV=300'"
    )

    ejecutar([
        "ffmpeg", "-y",
        "-i", "recursos/video_sin_audio.mp4",
        "-i", "recursos/voz.mp3",
        "-i", "recursos/musica.mp3",
        "-vf", subtitulos,
        "-filter_complex",
        "[2:a]volume=0.12[m];"
        "[1:a][m]amix=inputs=2:duration=first:"
        "dropout_transition=2[a]",
        "-map", "0:v",
        "-map", "[a]",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "22",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-shortest",
        "videos/video.mp4"
    ])

    print("VIDEO TERMINADO CORRECTAMENTE")

async def principal():

    print("INICIANDO CODIGO DEL EXITO")

    await crear_voz()
    crear_video()

    print("VIDEO LISTO PARA PUBLICAR")

if __name__ == "__main__":
    asyncio.run(principal())
