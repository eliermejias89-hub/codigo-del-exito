
import os
import json
import asyncio
import subprocess
import urllib.request
import urllib.parse
from PIL import Image
import edge_tts

PIXABAY_API_KEY = os.environ.get("PIXABAY_API_KEY", "").strip()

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

async def crear_voz():
    texto = " ".join(MENSAJES)
    voz = edge_tts.Communicate(texto, VOZ)
    await voz.save("videos/voz.mp3")

def buscar_pixabay(consulta):
    if not PIXABAY_API_KEY:
        raise RuntimeError("Falta configurar PIXABAY_API_KEY en GitHub Secrets")

    parametros = urllib.parse.urlencode({
        "key": PIXABAY_API_KEY,
        "q": consulta,
        "per_page": 15,
        "safesearch": "true"
    })

    url = "https://pixabay.com/api/videos/?" + parametros

    peticion = urllib.request.Request(
        url,
        headers={"User-Agent": "CodigoDelExito/1.0"}
    )

    with urllib.request.urlopen(peticion, timeout=40) as respuesta:
        datos = json.loads(respuesta.read().decode("utf-8"))

    resultados = datos.get("hits", [])

    if not resultados:
        raise RuntimeError("Pixabay no encontró vídeos: " + consulta)

    video = resultados[0]["videos"]

    enlace = (
        video.get("large", {}).get("url")
        or video.get("medium", {}).get("url")
        or video.get("small", {}).get("url")
    )

    if not enlace:
        raise RuntimeError("No se encontró un archivo de vídeo")

    return enlace

def descargar_video(consulta, destino):
    print("BUSCANDO EN PIXABAY:", consulta)

    url = buscar_pixabay(consulta)

    peticion = urllib.request.Request(
        url,
        headers={"User-Agent": "CodigoDelExito/1.0"}
    )

    with urllib.request.urlopen(peticion, timeout=120) as respuesta:
        with open(destino, "wb") as archivo:
            while True:
                bloque = respuesta.read(1024 * 1024)
                if not bloque:
                    break
                archivo.write(bloque)

    print("VIDEO DESCARGADO:", destino)

def crear_animacion():
    consultas = [
        "motivational success",
        "mountain sunrise",
        "person running nature",
        "beautiful cinematic landscape"
    ]

    segmentos = []

    for i, consulta in enumerate(consultas):
        original = f"videos/original_{i}.mp4"
        segmento = f"videos/segmento_{i}.mp4"

        descargar_video(consulta, original)

        ejecutar([
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", original,
            "-t", str(DURACION // 4),
            "-vf",
            f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},fps={FPS},setsar=1",
            "-an",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "22",
            "-pix_fmt", "yuv420p",
            segmento
        ])

        segmentos.append(os.path.abspath(segmento))

    with open("videos/lista.txt", "w", encoding="utf-8") as archivo:
        for segmento in segmentos:
            archivo.write(f"file '{segmento}'\n")

    ejecutar([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", "videos/lista.txt",
        "-c", "copy",
        "videos/animacion.mp4"
    ])

def crear_subtitulos():
    total = sum(len(x) for x in MENSAJES)
    actual = 0

    def tiempo(segundos):
        ms = int(segundos * 1000)
        horas, ms = divmod(ms, 3600000)
        minutos, ms = divmod(ms, 60000)
        seg, ms = divmod(ms, 1000)
        return f"{horas:02}:{minutos:02}:{seg:02},{ms:03}"

    with open("videos/subtitulos.srt", "w",
              encoding="utf-8") as archivo:

        for i, frase in enumerate(MENSAJES, 1):
            duracion = DURACION * len(frase) / total

            archivo.write(
                f"{i}\n"
                f"{tiempo(actual)} --> "
                f"{tiempo(actual + duracion)}\n"
                f"{frase}\n\n"
            )

            actual += duracion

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
        "duration=longest:dropout_transition=2[a]",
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
    print("CREANDO VOZ...")
    asyncio.run(crear_voz())

    print("BUSCANDO VIDEOS REALES EN PIXABAY...")
    crear_animacion()

    print("CREANDO SUBTITULOS...")
    crear_subtitulos()

    print("CREANDO MUSICA...")
    crear_musica()

    print("MONTANDO VIDEO...")
    montar_video()

    print("VIDEO CREADO: videos/video.mp4")

if __name__ == "__main__":
    principal()
