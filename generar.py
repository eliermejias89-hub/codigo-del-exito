
import os
import re
import math
import asyncio
import subprocess
from PIL import Image, ImageDraw, ImageFont
import edge_tts

os.makedirs("videos", exist_ok=True)
os.makedirs("recursos", exist_ok=True)

# =====================================
# CODIGO DEL EXITO
# =====================================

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

ANCHO = 720
ALTO = 1280

def ejecutar(cmd):
    subprocess.run(cmd, check=True)

def fuente(tamano):
    rutas = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for ruta in rutas:
        if os.path.exists(ruta):
            return ImageFont.truetype(ruta, tamano)
    return ImageFont.load_default()

# =====================================
# VOZ
# =====================================

async def crear_voz():
    print("Creando narración...")
    voz = edge_tts.Communicate(
        MENSAJE,
        VOZ,
        rate="-5%",
        volume="+0%"
    )
    await voz.save("recursos/voz.mp3")

# =====================================
# CREAR ESCENAS CINEMATOGRAFICAS
# =====================================

def fondo_degradado(tipo, numero):

    imagen = Image.new("RGB", (ANCHO, ALTO))
    pixeles = imagen.load()

    paletas = [
        ((8, 12, 25), (112, 65, 30)),
        ((9, 15, 29), (24, 65, 75)),
        ((12, 12, 22), (95, 48, 24)),
        ((7, 15, 27), (30, 55, 72)),
        ((12, 10, 23), (100, 65, 27)),
        ((8, 13, 24), (36, 53, 75)),
        ((10, 12, 22), (91, 53, 29)),
        ((7, 13, 25), (42, 65, 66))
    ]

    arriba, abajo = paletas[numero % len(paletas)]

    for y in range(ALTO):
        t = y / ALTO
        for x in range(ANCHO):
            luz = max(0, 1 - abs(x - ANCHO * 0.65) / ANCHO)
            r = int(arriba[0] * (1-t) + abajo[0] * t + luz*18)
            g = int(arriba[1] * (1-t) + abajo[1] * t + luz*12)
            b = int(arriba[2] * (1-t) + abajo[2] * t + luz*5)
            pixeles[x, y] = (
                min(255, r), min(255, g), min(255, b)
            )

    return imagen

def dibujar_persona(draw, x, y, escala=1, corriendo=False):

    color = (12, 14, 19)

    radio = int(35 * escala)
    draw.ellipse(
        (x-radio, y-int(230*escala),
         x+radio, y-int(230*escala)+radio*2),
        fill=color
    )

    draw.polygon([
        (x-int(35*escala), y-int(180*escala)),
        (x+int(35*escala), y-int(180*escala)),
        (x+int(65*escala), y-int(65*escala)),
        (x-int(65*escala), y-int(65*escala))
    ], fill=color)

    if corriendo:
        draw.line(
            (x, y-int(100*escala),
             x-int(110*escala), y-int(30*escala)),
            fill=color, width=int(27*escala)
        )
        draw.line(
            (x, y-int(100*escala),
             x+int(105*escala), y-int(170*escala)),
            fill=color, width=int(27*escala)
        )
        draw.line(
            (x, y-int(65*escala),
             x-int(105*escala), y+int(75*escala)),
            fill=color, width=int(32*escala)
        )
        draw.line(
            (x, y-int(65*escala),
             x+int(130*escala), y+int(55*escala)),
            fill=color, width=int(32*escala)
        )
    else:
        draw.line(
            (x-int(25*escala), y-int(65*escala),
             x-int(70*escala), y+int(70*escala)),
            fill=color, width=int(32*escala)
        )
        draw.line(
            (x+int(25*escala), y-int(65*escala),
             x+int(75*escala), y+int(70*escala)),
            fill=color, width=int(32*escala)
        )
        draw.line(
            (x-int(25*escala), y-int(165*escala),
             x-int(75*escala), y-int(45*escala)),
            fill=color, width=int(25*escala)
        )
        draw.line(
            (x+int(25*escala), y-int(165*escala),
             x+int(75*escala), y-int(45*escala)),
            fill=color, width=int(25*escala)
        )

def crear_escena(numero):

    imagen = fondo_degradado("cine", numero)
    draw = ImageDraw.Draw(imagen)

    # Luz cinematográfica
    draw.ellipse(
        (390, 180, 900, 690),
        fill=(105, 69, 35)
    )

    # Siluetas de edificios
    for i in range(9):
        x = i * 95 - 20
        altura = 250 + ((i * 73 + numero * 31) % 350)
        draw.rectangle(
            (x, 850-altura, x+75, 1000),
            fill=(9, 13, 22)
        )
        for wy in range(850-altura+25, 950, 65):
            for wx in range(x+15, x+65, 25):
                draw.rectangle(
                    (wx, wy, wx+7, wy+12),
                    fill=(112, 91, 55)
                )

    # Suelo
    draw.rectangle(
        (0, 1000, ANCHO, ALTO),
        fill=(7, 10, 17)
    )

    tipo = numero % 4

    if tipo == 0:
        # Persona caminando hacia la ciudad
        dibujar_persona(draw, 365, 1120, 1.45)
    elif tipo == 1:
        # Persona trabajando frente a un escritorio
        draw.rectangle(
            (110, 820, 610, 855),
            fill=(23, 25, 31)
        )
        draw.rectangle(
            (280, 570, 455, 810),
            fill=(8, 13, 20)
        )
        draw.rectangle(
            (295, 585, 440, 790),
            fill=(36, 73, 88)
        )
        dibujar_persona(draw, 355, 1120, 1.2)
    elif tipo == 2:
        # Persona entrenando
        dibujar_persona(draw, 360, 1120, 1.5, True)
    else:
        # Persona mirando el horizonte
        dibujar_persona(draw, 360, 1120, 1.5)

    # Líneas de luz decorativas
    for i in range(6):
        y = 1030 + i * 38
        draw.line(
            (0, y, ANCHO, y-15),
            fill=(47, 38, 29),
            width=2
        )

    imagen.save(f"recursos/escena{numero}.png")

# =====================================
# SUBTITULOS
# =====================================

def crear_subtitulos(duracion):

    frases = re.split(
        r"(?<=[.!?])\s+",
        MENSAJE.strip()
    )
    frases = [f.strip() for f in frases if f.strip()]

    pesos = [max(1, len(f)) for f in frases]
    total = sum(pesos)
    acumulado = 0

    def reloj(s):
        h = int(s // 3600)
        m = int((s % 3600) // 60)
        sec = int(s % 60)
        ms = int((s % 1) * 1000)
        return f"{h:02}:{m:02}:{sec:02},{ms:03}"

    with open(
        "videos/subtitulos.srt",
        "w",
        encoding="utf-8"
    ) as f:

        for n, frase in enumerate(frases, 1):

            inicio = duracion * acumulado / total
            acumulado += pesos[n-1]
            final = duracion * acumulado / total

            palabras = frase.split()
            lineas = []
            linea = ""

            for palabra in palabras:
                prueba = (linea + " " + palabra).strip()
                if len(prueba) > 28 and linea:
                    lineas.append(linea)
                    linea = palabra
                else:
                    linea = prueba

            if linea:
                lineas.append(linea)

            texto = "\\N".join(lineas)

            f.write(
                f"{n}\n"
                f"{reloj(inicio)} --> {reloj(final)}\n"
                f"{texto}\n\n"
            )

# =====================================
# MUSICA MOTIVADORA
# =====================================

def crear_musica(duracion):

    sonido = (
        "0.035*(sin(2*PI*110*t)"
        "+sin(2*PI*164.81*t)*0.7"
        "+sin(2*PI*220*t)*0.5"
        "+sin(2*PI*329.63*t)*0.3)"
    )

    ejecutar([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"aevalsrc={sonido}:s=44100:d={duracion}",
        "-af",
        f"afade=t=in:d=2,afade=t=out:st={max(0,duracion-3)}:d=3",
        "-q:a", "4",
        "recursos/musica.mp3"
    ])

# =====================================
# MONTAR VIDEO
# =====================================

def obtener_duracion(ruta):

    salida = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        ruta
    ])

    return float(salida.decode().strip())

def crear_video():

    duracion = obtener_duracion("recursos/voz.mp3")

    cantidad = 8
    duracion_escena = duracion / cantidad

    segmentos = []

    for numero in range(cantidad):

        print("Creando escena cinematográfica", numero+1)

        crear_escena(numero)

        salida = f"videos/parte{numero}.mp4"

        frames = max(1, int(duracion_escena * 30))

        ejecutar([
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", f"recursos/escena{numero}.png",
            "-t", str(duracion_escena),
            "-vf",
            (
                f"zoompan=z='min(zoom+0.00035,1.12)':"
                f"d={frames}:s=720x1280:fps=30,"
                "format=yuv420p"
            ),
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",
            "-pix_fmt", "yuv420p",
            salida
        ])

        segmentos.append(salida)

    with open(
        "recursos/lista.txt",
        "w",
        encoding="utf-8"
    ) as f:
        for segmento in segmentos:
            f.write(f"file '../{segmento}'\n")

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

    estilo = (
        "subtitles=videos/subtitulos.srt:"
        "force_style='"
        "FontName=DejaVu Sans,"
        "FontSize=36,"
        "Bold=1,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,"
        "BorderStyle=1,"
        "Outline=3,"
        "Shadow=2,"
        "Alignment=2,"
        "MarginL=45,"
        "MarginR=45,"
        "MarginV=220'"
    )

    ejecutar([
        "ffmpeg", "-y",
        "-i", "recursos/video_sin_audio.mp4",
        "-i", "recursos/voz.mp3",
        "-i", "recursos/musica.mp3",
        "-vf", estilo,
        "-filter_complex",
        "[2:a]volume=0.12[m];"
        "[1:a][m]amix=inputs=2:duration=first[a]",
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
