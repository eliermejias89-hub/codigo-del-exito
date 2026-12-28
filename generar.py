

import os
import re
import json
import math
import random
import asyncio
import subprocess
import urllib.request
import urllib.parse
from html import unescape
from PIL import Image, ImageDraw, ImageFont
import edge_tts

os.makedirs("videos", exist_ok=True)
os.makedirs("recursos", exist_ok=True)

VOZ = "es-MX-JorgeNeural"

MENSAJE = """
No esperes a que la vida cambie por sí sola. 
El éxito comienza cuando decides levantarte y trabajar por tus sueños.

Cada día tienes dos opciones: buscar excusas o encontrar soluciones.
Las personas que alcanzan grandes metas no son las que nunca fracasan.
Son las que se levantan después de cada caída.

Entrena tu mente, cuida tu cuerpo y trabaja con disciplina.
Mientras otros esperan el momento perfecto, tú puedes empezar hoy.

No importa de dónde vienes. Lo que importa es hacia dónde vas.
Construye tu futuro con esfuerzo, paciencia y determinación.

Recuerda esto: tu mayor competencia eres tú mismo.
Sé mejor que ayer. No te rindas.
El Código del Éxito comienza contigo.
"""

def ejecutar(comando):
    subprocess.run(comando, check=True)

def buscar_video(tema, destino):
    api = "https://commons.wikimedia.org/w/api.php"

    parametros = {
        "action": "query",
        "generator": "search",
        "gsrsearch": tema + " filetype:video",
        "gsrnamespace": 6,
        "gsrlimit": 20,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "format": "json"
    }

    url = api + "?" + urllib.parse.urlencode(parametros)
    solicitud = urllib.request.Request(
        url,
        headers={"User-Agent": "CodigoDelExito/1.0"}
    )

    try:
        with urllib.request.urlopen(solicitud, timeout=30) as respuesta:
            datos = json.loads(respuesta.read())

        paginas = datos.get("query", {}).get("pages", {})

        for pagina in paginas.values():
            info = pagina.get("imageinfo", [{}])[0]
            mime = info.get("mime", "")

            if not mime.startswith("video/"):
                continue

            metadata = info.get("extmetadata", {})
            licencia = metadata.get("LicenseShortName", {}).get("value", "")
            licencia = re.sub("<.*?>", "", unescape(licencia)).lower()

            if "public domain" not in licencia and "cc0" not in licencia:
                continue

            video_url = info.get("url")
            if not video_url:
                continue

            solicitud = urllib.request.Request(
                video_url,
                headers={"User-Agent": "CodigoDelExito/1.0"}
            )

            with urllib.request.urlopen(solicitud, timeout=60) as entrada:
                contenido = entrada.read(40 * 1024 * 1024 + 1)

            if len(contenido) > 40 * 1024 * 1024:
                continue

            with open(destino, "wb") as archivo:
                archivo.write(contenido)

            print("Vídeo encontrado:", pagina["title"])
            return True

    except Exception as error:
        print("No se pudo descargar esta escena:", error)

    return False

def crear_respaldo(texto, destino):
    imagen = Image.new("RGB", (1080, 1920))
    pixeles = imagen.load()

    for y in range(1920):
        for x in range(1080):
            tono = int(15 + 35 * y / 1920)
            pixeles[x, y] = (tono, tono + 5, tono + 25)

    dibujo = ImageDraw.Draw(imagen)

    try:
        fuente = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            65
        )
    except Exception:
        fuente = ImageFont.load_default()

    palabras = texto.split()
    lineas = []
    linea = ""

    for palabra in palabras:
        prueba = (linea + " " + palabra).strip()
        if len(prueba) > 20:
            lineas.append(linea)
            linea = palabra
        else:
            linea = prueba

    if linea:
        lineas.append(linea)

    y = 800
    for linea in lineas:
        dibujo.text(
            (540, y),
            linea,
            font=fuente,
            fill="white",
            anchor="mm"
        )
        y += 90

    imagen.save(destino)

def crear_subtitulos(duracion):
    frases = re.split(r"(?<=[.!?])\s+", MENSAJE.strip())
    frases = [f.strip() for f in frases if f.strip()]

    pesos = [max(1, len(f)) for f in frases]
    total = sum(pesos)
    actual = 0

    def tiempo(segundos):
        horas = int(segundos // 3600)
        minutos = int((segundos % 3600) // 60)
        segundos_enteros = int(segundos % 60)
        milisegundos = int((segundos - int(segundos)) * 1000)
        return f"{horas:02}:{minutos:02}:{segundos_enteros:02},{milisegundos:03}"

    with open("videos/subtitulos.srt", "w", encoding="utf-8") as archivo:
        for numero, frase in enumerate(frases, 1):
            inicio = duracion * actual / total
            actual += pesos[numero - 1]
            final = duracion * actual / total

            archivo.write(
                f"{numero}\n"
                f"{tiempo(inicio)} --> {tiempo(final)}\n"
                f"{frase}\n\n"
            )

def duracion_audio(ruta):
    resultado = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        ruta
    ])
    return float(resultado.decode().strip())

async def crear_voz():
    comunicacion = edge_tts.Communicate(
        MENSAJE,
        VOZ,
        rate="-5%",
        volume="+0%"
    )
    await comunicacion.save("recursos/voz.mp3")

def crear_musica(duracion):
    expresion = (
        "0.035*(sin(2*PI*110*t)"
        "+0.025*sin(2*PI*164.81*t)"
        "+0.020*sin(2*PI*220*t)"
        "+0.012*sin(2*PI*329.63*t))"
        "*(0.75+0.25*sin(2*PI*0.12*t))"
    )

    ejecutar([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"aevalsrc={expresion}:s=44100:d={duracion}",
        "-af", "afade=t=in:d=2,afade=t=out:st="
               + str(max(1, duracion - 3)) + ":d=3",
        "-q:a", "4",
        "recursos/musica.mp3"
    ])

def crear_video():
    escenas = [
        ("sports car driving", "Coches y movimiento"),
        ("athlete running training", "Entrenamiento"),
        ("business city skyline", "Empresas y ciudades")
    ]

    duracion = duracion_audio("recursos/voz.mp3")
    duracion_escena = duracion / len(escenas)
    segmentos = []

    for numero, (busqueda, texto) in enumerate(escenas):
        clip = f"recursos/escena{numero}.webm"
        segmento = f"videos/parte{numero}.mp4"

        encontrado = buscar_video(busqueda, clip)

        if encontrado:
            entrada = [
                "-stream_loop", "-1",
                "-i", clip
            ]
            filtro = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,setsar=1,fps=30"
            )
        else:
            imagen = f"recursos/respaldo{numero}.jpg"
            crear_respaldo(texto, imagen)
            entrada = ["-loop", "1", "-i", imagen]
            filtro = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,"
                "zoompan=z='min(zoom+0.0005,1.12)':"
                "d=1:s=1080x1920:fps=30"
            )

        ejecutar([
            "ffmpeg", "-y",
            *entrada,
            "-t", str(duracion_escena),
            "-vf", filtro,
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "24",
            "-pix_fmt", "yuv420p",
            segmento
        ])

        segmentos.append(segmento)

    with open("recursos/lista.txt", "w") as archivo:
        for segmento in segmentos:
            archivo.write(
                "file '" + os.path.basename(segmento) + "'\n"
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

    filtro_subtitulos = (
        "subtitles=videos/subtitulos.srt:"
        "force_style='FontName=DejaVu Sans,"
        "FontSize=24,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,BorderStyle=1,"
        "Outline=3,Shadow=1,Alignment=2,MarginV=120'"
    )

    ejecutar([
        "ffmpeg", "-y",
        "-i", "recursos/video_sin_audio.mp4",
        "-i", "recursos/voz.mp3",
        "-i", "recursos/musica.mp3",
        "-vf", filtro_subtitulos,
        "-filter_complex",
        "[2:a]volume=0.16[musica];"
        "[1:a][musica]amix=inputs=2:duration=first[audio]",
        "-map", "0:v",
        "-map", "[audio]",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-pix_fmt", "yuv420p",
        "videos/video.mp4"
    ])

    print("VÍDEO TERMINADO: videos/video.mp4")

async def principal():
    await crear_voz()
    crear_video()

if __name__ == "__main__":
    asyncio.run(principal())
