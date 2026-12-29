

#!/usr/bin/env python3
import os
import asyncio
import random
import subprocess
import tempfile
from pathlib import Path

import requests
import edge_tts

ANCHO = 720
ALTO = 1280
FPS = 24
DURACION = 60

SALIDA = Path("videos/video.mp4")
API_KEY = os.getenv("PIXABAY_API_KEY", "")

DIALOGO = [
    ("Jorge", "No sé si voy a conseguirlo. Llevo mucho tiempo intentándolo."),
    ("Dalia", "No te rindas ahora. Todo lo que has superado cuenta."),
    ("Jorge", "A veces siento que avanzo demasiado despacio."),
    ("Dalia", "No importa la velocidad. Importa que no te detengas."),
    ("Jorge", "¿Y si vuelvo a fallar?"),
    ("Dalia", "Aprende, levántate y vuelve a intentarlo."),
    ("Jorge", "No puedo seguir esperando resultados sin actuar."),
    ("Dalia", "Cree en ti y trabaja por tus sueños."),
    ("Jorge", "Hoy voy a dar un paso más."),
    ("Dalia", "¡El éxito se construye un día a la vez!")
]

VOCES = {
    "Jorge": "es-MX-JorgeNeural",
    "Dalia": "es-MX-DaliaNeural"
}

def ejecutar(cmd):
    subprocess.run(cmd, check=True)

def buscar_videos():
    if not API_KEY:
        raise RuntimeError("Falta el secreto PIXABAY_API_KEY")

    carpeta = Path("videos/recursos")
    carpeta.mkdir(parents=True, exist_ok=True)
    resultados = []
    vistos = set()

    busquedas = [
        "3d animated people talking",
        "3d animation characters",
        "animated 3d human characters",
        "3d cartoon animation"
    ]

    for termino in busquedas:
        r = requests.get(
            "https://pixabay.com/api/videos/",
            params={
                "key": API_KEY,
                "q": termino,
                "safesearch": "true",
                "per_page": 20
            },
            timeout=30
        )
        r.raise_for_status()

        for video in r.json().get("hits", []):
            opciones = video.get("videos", {})
            url = (opciones.get("large") or opciones.get("medium") or {}).get("url")

            if url and url not in vistos:
                vistos.add(url)
                resultados.append(url)

    archivos = []

    for i, url in enumerate(resultados[:12]):
        destino = carpeta / f"clip_{i}.mp4"
        try:
            r = requests.get(url, timeout=90)
            r.raise_for_status()
            destino.write_bytes(r.content)
            if len(r.content) > 100000:
                archivos.append(destino)
        except requests.RequestException:
            pass

    if not archivos:
        raise RuntimeError("No se encontraron vídeos descargables")

    return archivos

async def crear_voces(carpeta):
    audios = []

    for i, (personaje, frase) in enumerate(DIALOGO):
        archivo = carpeta / f"voz_{i}.mp3"

        comunicacion = edge_tts.Communicate(
            frase,
            VOCES[personaje],
            rate="+0%"
        )

        await comunicacion.save(str(archivo))
        audios.append(archivo)

    return audios

def duracion_audio(archivo):
    resultado = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(archivo)
    ], text=True)

    return float(resultado.strip())

def preparar_clip(origen, destino, segundos):
    ejecutar([
        "ffmpeg", "-y",
        "-i", str(origen),
        "-t", str(segundos),
        "-vf",
        f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=increase,"
        f"crop={ANCHO}:{ALTO},fps={FPS},setsar=1",
        "-an",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        str(destino)
    ])

def crear_video(clips, audios, carpeta):
    SALIDA.parent.mkdir(parents=True, exist_ok=True)

    silencio = carpeta / "silencio.mp3"

    ejecutar([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "anullsrc=r=44100:cl=stereo",
        "-t", "0.35",
        "-q:a", "9",
        str(silencio)
    ])

    duracion_total = sum(duracion_audio(a) + 0.35 for a in audios)

    if duracion_total > DURACION:
        raise RuntimeError("El diálogo es demasiado largo para 60 segundos")

    lista_audio = carpeta / "audio.txt"

    with lista_audio.open("w", encoding="utf-8") as f:
        for audio in audios:
            f.write(f"file '{audio.resolve().as_posix()}'\n")
            f.write(f"file '{silencio.resolve().as_posix()}'\n")

    dialogo = carpeta / "dialogo.mp3"

    ejecutar([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(lista_audio),
        "-c", "copy",
        str(dialogo)
    ])

    audio_final = carpeta / "audio_final.mp3"

    ejecutar([
        "ffmpeg", "-y",
        "-i", str(dialogo),
        "-af", f"apad=pad_dur={max(0, DURACION-duracion_total)}",
        "-t", str(DURACION),
        "-codec:a", "libmp3lame",
        "-b:a", "192k",
        str(audio_final)
    ])

    random.shuffle(clips)

    partes = []
    tiempo = DURACION / len(clips)

    for i, clip in enumerate(clips):
        parte = carpeta / f"parte_{i}.mp4"
        preparar_clip(clip, parte, tiempo)
        partes.append(parte)

    lista_video = carpeta / "video.txt"

    with lista_video.open("w", encoding="utf-8") as f:
        for parte in partes:
            f.write(f"file '{parte.resolve().as_posix()}'\n")

    video = carpeta / "video.mp4"

    ejecutar([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(lista_video),
        "-c", "copy",
        str(video)
    ])

    ejecutar([
        "ffmpeg", "-y",
        "-i", str(video),
        "-i", str(audio_final),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-t", str(DURACION),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(SALIDA)
    ])

def main():
    for programa in ["ffmpeg", "ffprobe"]:
        subprocess.run(
            [programa, "-version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )

    clips = buscar_videos()

    with tempfile.TemporaryDirectory() as temporal:
        carpeta = Path(temporal)
        audios = asyncio.run(crear_voces(carpeta))
        crear_video(clips, audios, carpeta)

    print("Vídeo creado:", SALIDA)

if __name__ == "__main__":
    main()
