

import os
import re
import json
import asyncio
import subprocess
import urllib.request
import urllib.parse
import html
from PIL import Image, ImageDraw, ImageFont
import edge_tts

# =====================================
# CODIGO DEL EXITO
# =====================================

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

# Escenas que buscará automáticamente
TEMAS = [
    "person walking city street",
    "man working office computer",
    "woman working laptop",
    "businessman walking city",
    "construction worker working",
    "people working together office",
    "person walking sunrise road",
    "athlete running training",
    "worker building construction",
    "person climbing stairs fitness",
    "person working workshop",
    "business meeting teamwork"
]

def ejecutar(comando):
    subprocess.run(comando, check=True)

# =====================================
# VOZ
# =====================================

async def crear_voz():
    print("Creando voz...")

    tts = edge_tts.Communicate(
        MENSAJE,
        VOZ,
        rate="-5%",
        volume="+0%"
    )

    await tts.save("recursos/voz.mp3")

# =====================================
# BUSCAR VIDEOS REALES
# =====================================

def consultar_api(parametros):
    url = (
        "https://commons.wikimedia.org/w/api.php?"
        + urllib.parse.urlencode(parametros)
    )

    solicitud = urllib.request.Request(
        url,
        headers={"User-Agent": "CodigoDelExito/2.0"}
    )

    with urllib.request.urlopen(
        solicitud, timeout=30
    ) as respuesta:
        return json.loads(respuesta.read())

def buscar_video(tema, numero):
    try:
        datos = consultar_api({
            "action": "query",
            "list": "search",
            "srsearch": tema + " filemime:video",
            "srnamespace": 6,
            "srlimit": 20,
            "format": "json"
        })

        resultados = datos.get(
            "query", {}
        ).get("search", [])

        for resultado in resultados:

            pagina = consultar_api({
                "action": "query",
                "pageids": resultado["pageid"],
                "prop": "imageinfo",
                "iiprop": "url|mime|extmetadata",
                "format": "json"
            })

            paginas = pagina.get(
                "query", {}
            ).get("pages", {})

            for p in paginas.values():

                info = p.get("imageinfo", [{}])[0]

                if not info.get("mime", "").startswith("video/"):
                    continue

                metadata = info.get("extmetadata", {})

                licencia = html.unescape(
                    metadata.get(
                        "LicenseShortName", {}
                    ).get("value", "")
                )

                licencia = re.sub(
                    "<.*?>", "", licencia
                ).lower()

                permitida = any(
                    x in licencia
                    for x in [
                        "public domain",
                        "cc0",
                        "cc by",
                        "cc-by",
                        "cc by-sa",
                        "cc-by-sa"
                    ]
                )

                if not permitida:
                    continue

                if "nc" in licencia or "nd" in licencia:
                    continue

                url_video = info.get("url")

                if not url_video:
                    continue

                destino = f"recursos/escena{numero}.video"

                solicitud = urllib.request.Request(
                    url_video,
                    headers={
                        "User-Agent": "CodigoDelExito/2.0"
                    }
                )

                with urllib.request.urlopen(
                    solicitud, timeout=90
                ) as entrada:

                    contenido = entrada.read(
                        100 * 1024 * 1024 + 1
                    )

                if len(contenido) > 100 * 1024 * 1024:
                    continue

                with open(destino, "wb") as archivo:
                    archivo.write(contenido)

                with open(
                    "recursos/creditos.txt",
                    "a",
                    encoding="utf-8"
                ) as creditos:

                    creditos.write(
                        f"{p.get('title')}\n"
                        f"Licencia: {licencia}\n"
                        f"Fuente: {url_video}\n\n"
                    )

                print("VIDEO ENCONTRADO:", tema)

                return destino

    except Exception as error:
        print("Error buscando escena:", error)

    return None

# =====================================
# DESCARGAR VARIAS ESCENAS
# =====================================

def descargar_escenas():

    print("Buscando vídeos reales...")

    if os.path.exists("recursos/creditos.txt"):
        os.remove("recursos/creditos.txt")

    videos = []

    for tema in TEMAS:

        if len(videos) >= 8:
            break

        numero = len(videos)

        video = buscar_video(tema, numero)

        if video and video not in videos:
            videos.append(video)

    if len(videos) < 4:
        raise RuntimeError(
            "No se encontraron suficientes vídeos reales. "
            "No se crearán fondos vacíos ni fotografías."
        )

    print("Escenas descargadas:", len(videos))

    return videos

# =====================================
# DURACION
# =====================================

def obtener_duracion(ruta):

    resultado = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        ruta
    ])

    return float(resultado.decode().strip())

# =====================================
# SUBTITULOS GRANDES Y LEGIBLES
# =====================================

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

    frases = [
        f.strip() for f in frases if f.strip()
    ]

    pesos = [max(1, len(f)) for f in frases]

    total = sum(pesos)
    acumulado = 0

    def reloj(segundos):

        horas = int(segundos // 3600)
        minutos = int((segundos % 3600) // 60)
        segundos_enteros = int(segundos % 60)
        milisegundos = int(
            (segundos % 1) * 1000
        )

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

            texto = dividir_frase(frase)

            archivo.write(
                f"{numero}\n"
                f"{reloj(inicio)} --> {reloj(final)}\n"
                f"{texto}\n\n"
            )

# =====================================
# MUSICA DE FONDO
# =====================================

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

# =====================================
# CREAR VIDEO
# =====================================

def crear_video():

    escenas = descargar_escenas()

    duracion = obtener_duracion(
        "recursos/voz.mp3"
    )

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

    # Unir todas las escenas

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

    # Subtitulos

    crear_subtitulos(duracion)

    # Musica

    crear_musica(duracion)

    # Letras grandes, blancas y legibles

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

    # Mezclar voz y musica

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

# =====================================
# INICIO
# =====================================

async def principal():

    print("INICIANDO CODIGO DEL EXITO")

    await crear_voz()

    crear_video()

    print("VIDEO LISTO PARA PUBLICAR")

if __name__ == "__main__":
    asyncio.run(principal())
