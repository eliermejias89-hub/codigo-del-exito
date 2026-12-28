
import os
import math
import asyncio
import subprocess
from PIL import Image, ImageDraw
import edge_tts

# =====================================
# CODIGO DEL EXITO
# =====================================

os.makedirs("videos", exist_ok=True)

W, H = 720, 1280
FPS = 12
DURACION = 48
VOZ = "es-MX-JorgeNeural"

MENSAJES = [
    "No esperes el momento perfecto. Empieza hoy y construye tu propio éxito.",
    "Cada pequeño esfuerzo de hoy te acerca a la vida que deseas mañana.",
    "La disciplina te lleva más lejos que la motivación pasajera.",
    "Cree en ti, trabaja en silencio y deja que tus resultados hablen."
]

def ejecutar(comando):
    subprocess.run(comando, check=True)

async def crear_voz(texto, salida):
    voz = edge_tts.Communicate(
        texto,
        VOZ,
        rate="+0%",
        volume="+0%"
    )
    await voz.save(salida)

def fondo(tipo):
    colores = [
        ((15, 38, 54), (39, 91, 78)),
        ((22, 31, 49), (63, 65, 89)),
        ((30, 43, 57), (88, 103, 110)),
        ((26, 43, 61), (48, 91, 111))
    ]

    arriba, abajo = colores[tipo]
    im = Image.new("RGB", (1, H))

    pixeles = []
    for y in range(H):
        t = y / (H - 1)
        color = tuple(
            int(arriba[k] * (1-t) + abajo[k] * t)
            for k in range(3)
        )
        pixeles.append(color)

    im.putdata(pixeles)
    im = im.resize((W, H))

    d = ImageDraw.Draw(im, "RGBA")

    d.ellipse(
        (500, 110, 680, 290),
        fill=(255, 224, 160, 45)
    )

    if tipo in (0, 3):
        d.rectangle(
            (0, 970, W, H),
            fill=(17, 43, 43, 255)
        )

        for x in range(35, W, 145):
            d.rectangle(
                (x, 600, x+13, 1000),
                fill=(24, 48, 43, 255)
            )
            d.ellipse(
                (x-65, 500, x+80, 690),
                fill=(28, 76, 61, 210)
            )

    elif tipo == 1:
        d.rectangle(
            (0, 1000, W, H),
            fill=(30, 34, 43, 255)
        )

        for x in (90, 570):
            d.rectangle(
                (x, 480, x+12, 1000),
                fill=(120, 135, 145, 120)
            )

    else:
        d.rectangle(
            (0, 980, W, H),
            fill=(37, 47, 52, 255)
        )

        d.rectangle(
            (70, 650, 650, 675),
            fill=(95, 112, 119, 255)
        )

        d.rectangle(
            (100, 675, 115, 1000),
            fill=(65, 77, 83, 255)
        )

        d.rectangle(
            (600, 675, 615, 1000),
            fill=(65, 77, 83, 255)
        )

    return im

def segmento(d, puntos, color, ancho):
    puntos = [
        (int(x), int(y))
        for x, y in puntos
    ]

    d.line(
        puntos,
        fill=color,
        width=ancho,
        joint="curve"
    )

def persona(im, t, accion):
    d = ImageDraw.Draw(im, "RGBA")

    x = 355
    base = 1030
    fase = t * 7

    piel = (224, 177, 139, 255)
    ropa = (235, 239, 235, 255)
    pantalon = (28, 35, 48, 255)

    d.ellipse(
        (x-115, base-5, x+115, base+28),
        fill=(0, 0, 0, 65)
    )

    cabeza_y = base - 440

    d.ellipse(
        (x-43, cabeza_y-43, x+43, cabeza_y+43),
        fill=piel
    )

    segmento(
        d,
        [(x, cabeza_y+42), (x, base-230)],
        ropa,
        52
    )

    paso = math.sin(fase)

    if accion == 1:
        ang = (math.sin(fase) + 1) / 2
        mano_y = base - 280 - int(ang * 115)

        segmento(
            d,
            [(x-5, base-350), (x-65, mano_y)],
            ropa,
            25
        )

        segmento(
            d,
            [(x+5, base-350), (x+65, mano_y)],
            ropa,
            25
        )

        for sx in (-65, 65):
            d.rectangle(
                (x+sx-28, mano_y-13,
                 x+sx+28, mano_y+13),
                fill=(190, 198, 205, 255)
            )

    elif accion == 2:
        segmento(
            d,
            [(x-8, base-350),
             (x-70, base-260),
             (x+15, base-180)],
            ropa,
            25
        )

        segmento(
            d,
            [(x+8, base-350),
             (x+70, base-260),
             (x+145, base-180)],
            ropa,
            25
        )

    else:
        segmento(
            d,
            [(x-8, base-350),
             (x-70, base-260+int(paso*25)),
             (x-95, base-190)],
            ropa,
            25
        )

        segmento(
            d,
            [(x+8, base-350),
             (x+70, base-260-int(paso*25)),
             (x+95, base-190)],
            ropa,
            25
        )

    segmento(
        d,
        [(x, base-230),
         (x-45, base-115),
         (x-65+int(paso*45), base)],
        pantalon,
        31
    )

    segmento(
        d,
        [(x, base-230),
         (x+45, base-115),
         (x+65-int(paso*45), base)],
        pantalon,
        31
    )

def crear_fotograma(n, fondos):
    segundos = n / FPS

    escena = min(
        3,
        int(segundos / (DURACION / 4))
    )

    im = fondos[escena].copy()

    persona(
        im,
        segundos % 12,
        escena
    

return im


def crear_animacion():



    fondos = [fondo(i) for i in range(4)]

    comando = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "videos/animacion.mp4"
    ]

    proceso = subprocess.Popen(
        comando,
        stdin=subprocess.PIPE
    )

    try:
        for n in range(DURACION * FPS):
            imagen = crear_fotograma(n, fondos)
            proceso.stdin.write(imagen.tobytes())
    finally:
        proceso.stdin.close()

    if proceso.wait() != 0:
        raise RuntimeError("Error creando la animación")


def crear_subtitulos():
    total = sum(len(x) for x in MENSAJES)
    actual = 0

    def tiempo(segundos):
        ms = int(segundos * 1000)
        horas, ms = divmod(ms, 3600000)
        minutos, ms = divmod(ms, 60000)
        seg, ms = divmod(ms, 1000)

        return (
            f"{horas:02}:{minutos:02}:"
            f"{seg:02},{ms:03}"
        )

    with open(
        "videos/subtitulos.srt",
        "w",
        encoding="utf-8"
    ) as archivo:

        for i, frase in enumerate(MENSAJES, 1):
            duracion = DURACION * len(frase) / total

            inicio = actual
            final = actual + duracion

            archivo.write(
                f"{i}\n"
                f"{tiempo(inicio)} --> {tiempo(final)}\n"
                f"{frase}\n\n"
            )

            actual = final


def crear_musica():
    ejecutar([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i",
        f"aevalsrc=0.10*sin(2*PI*110*t)+"
        f"0.06*sin(2*PI*164.8*t)+"
        f"0.04*sin(2*PI*220*t):"
        f"s=44100:d={DURACION}",
        "-af",
        "afade=t=in:st=0:d=2,"
        "afade=t=out:st=43:d=5",
        "-c:a", "aac",
        "-b:a", "128k",
        "videos/musica.m4a"
    ])


def montar_video():
    subtitulos = (
        "subtitles=videos/subtitulos.srt:"
        "force_style='FontName=DejaVu Sans,"
        "FontSize=23,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00101010,"
        "BorderStyle=1,"
        "Outline=2,"
        "Shadow=1,"
        "Alignment=2,"
        "MarginV=170'"
    )

    ejecutar([
        "ffmpeg", "-y",
        "-i", "videos/animacion.mp4",
        "-i", "videos/voz.mp3",
        "-i", "videos/musica.m4a",
        "-vf", subtitulos,
        "-filter_complex",
        "[1:a]volume=1.35[voz];"
        "[2:a]volume=0.22[mus];"
        "[voz][mus]amix=inputs=2:"
        "duration=first:dropout_transition=2[a]",
        "-map", "0:v",
        "-map", "[a]",
        "-t", str(DURACION),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "21",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "videos/video.mp4"
    ])


def principal():
    texto = " ".join(MENSAJES)

    print("Creando voz...")
    asyncio.run(
        crear_voz(texto, "videos/voz.mp3")
    )

    print("Creando animación...")
    crear_animacion()

    print("Creando subtítulos...")
    crear_subtitulos()

    print("Creando música...")
    crear_musica()

    print("Montando video...")
    montar_video()

    print("VIDEO CREADO: videos/video.mp4")


if __name__ == "__main__":
    principal()