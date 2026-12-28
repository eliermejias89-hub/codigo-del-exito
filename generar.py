
import os
import asyncio
import subprocess
import textwrap
import urllib.request
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import edge_tts

os.makedirs("videos", exist_ok=True)

# NARRACIONES MOTIVACIONALES
mensajes = [
    """Escucha esto. Tu vida puede cambiar, pero primero tienes que cambiar tu manera de pensar. Deja de esperar que las oportunidades lleguen solas. Levántate, trabaja y construye aquello que siempre has soñado. No importa si hoy tienes poco dinero, si nadie cree en ti o si has fracasado muchas veces. Lo importante es que todavía tienes la oportunidad de intentarlo. Cada día que trabajas por tus objetivos estás construyendo una versión más fuerte de ti mismo. No gastes tu energía comparándote con los demás. Concéntrate en tu camino. Recuerda que la disciplina te llevará a lugares donde la motivación no puede llevarte. Trabaja por tu libertad, por tu familia y por tus sueños. Tu momento comienza cuando decides no rendirte.""",

    """Hay personas que sueñan con tener una vida diferente, pero pocas están dispuestas a pagar el precio del esfuerzo. Si quieres resultados extraordinarios, necesitas decisiones extraordinarias. Levántate temprano, aprende algo nuevo, administra tu dinero y trabaja incluso cuando no tengas ganas. No busques resultados de un día para otro. Las grandes cosas necesitan paciencia. Quizás hoy nadie vea tu esfuerzo, pero llegará el momento en que tus resultados hablarán por ti. No permitas que el miedo te detenga. No permitas que las opiniones de otros destruyan tus sueños. Sigue avanzando. Tu futuro no se construye con excusas, se construye con acciones. Cree en ti y convierte tus metas en tu prioridad.""",

    """Nunca confundas un comienzo difícil con un futuro imposible. Tal vez hoy estés luchando por conseguir lo básico, pero eso no significa que siempre será así. Aprende, trabaja, ahorra y desarrolla habilidades que te permitan crecer. El dinero no aparece por desearlo, se consigue creando valor y tomando buenas decisiones. No tengas miedo de comenzar desde abajo. Ten miedo de pasar toda tu vida sin intentarlo. Cada pequeño paso cuenta. Cada error puede enseñarte algo. Cada día es una nueva oportunidad para mejorar. No abandones tus sueños por un mal momento. Mantén la cabeza alta, fortalece tu mentalidad y sigue adelante. El éxito empieza dentro de ti."""
]

# Escoger mensaje diferente según la hora
ahora = datetime.utcnow()
indice = (ahora.timetuple().tm_yday + ahora.hour) % len(mensajes)
mensaje = mensajes[indice]

# VOZ MASCULINA LATINA
async def crear_voz():
    comunicacion = edge_tts.Communicate(
        mensaje,
        voice="es-MX-JorgeNeural",
        rate="-5%",
        pitch="-2Hz"
    )
    await comunicacion.save("videos/voz.mp3")

asyncio.run(crear_voz())

# IMAGENES CINEMATOGRAFICAS
imagenes = [
    "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=1080",
    "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=1080",
    "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=1080"
]

titulos = [
    "LUCHA POR TUS SUEÑOS",
    "CONSTRUYE TU FUTURO",
    "NUNCA TE RINDAS"
]

try:
    fuente_titulo = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 65
    )
    fuente_texto = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42
    )
except OSError:
    fuente_titulo = ImageFont.load_default()
    fuente_texto = ImageFont.load_default()

frases = [
    "El esfuerzo de hoy construye tu libertad de mañana.",
    "Tus decisiones de hoy determinan tu futuro.",
    "Cree en ti. Sigue avanzando."
]

def preparar_imagen(url, numero):
    ruta = f"videos/escena{numero}.jpg"

    try:
        solicitud = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(solicitud, timeout=25) as respuesta:
            with open(ruta, "wb") as archivo:
                archivo.write(respuesta.read())

        imagen = Image.open(ruta).convert("RGB")
        ancho, alto = imagen.size
        escala = max(1080 / ancho, 1920 / alto)
        imagen = imagen.resize(
            (int(ancho * escala), int(alto * escala))
        )
        x = (imagen.width - 1080) // 2
        y = (imagen.height - 1920) // 2
        imagen = imagen.crop((x, y, x + 1080, y + 1920))

    except Exception as error:
        print("Imagen alternativa:", error)
        imagen = Image.new("RGB", (1080, 1920), (15, 20, 45))

    # Oscurecer imagen para mejorar la lectura
    capa = Image.new("RGBA", (1080, 1920), (0, 0, 0, 105))
    imagen = Image.alpha_composite(imagen.convert("RGBA"), capa)
    dibujo = ImageDraw.Draw(imagen)

    dibujo.text(
        (540, 260),
        "CODIGO DEL EXITO",
        font=fuente_titulo,
        fill=(255, 205, 65),
        anchor="mm",
        stroke_width=2,
        stroke_fill="black"
    )

    dibujo.multiline_text(
        (540, 1050),
        textwrap.fill(frases[numero - 1], width=23),
        font=fuente_texto,
        fill="white",
        anchor="mm",
        align="center",
        spacing=30,
        stroke_width=2,
        stroke_fill="black"
    )

    imagen.convert("RGB").save(ruta, quality=90)
    return ruta

escenas = []
for i, url in enumerate(imagenes, start=1):
    escenas.append(preparar_imagen(url, i))

# MEDIR DURACION DE LA NARRACION
resultado = subprocess.run([
    "ffprobe", "-v", "error",
    "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1",
    "videos/voz.mp3"
], capture_output=True, text=True, check=True)

duracion = float(resultado.stdout.strip())
duracion_escena = duracion / 3

# CREAR ESCENAS CON MOVIMIENTO
segmentos = []

for i, imagen in enumerate(escenas):
    segmento = f"videos/parte{i}.mp4"
    segmentos.append(segmento)

    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", imagen,
        "-t", str(duracion_escena),
        "-vf",
        "scale=1200:2134,"
        "zoompan=z='min(zoom+0.0005,1.12)':"
        "d=1:s=1080x1920:fps=30,"
        "format=yuv420p",
        "-an",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-r", "30",
        segmento
    ], check=True)

# UNIR ESCENAS
with open("videos/lista.txt", "w") as archivo:
    for segmento in segmentos:
        archivo.write(f"file '{os.path.basename(segmento)}'\n")

subprocess.run([
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0",
    "-i", "videos/lista.txt",
    "-c", "copy",
    "videos/imagen.mp4"
], check=True)

# MUSICA AMBIENTAL ORIGINAL GENERADA
musica = (
    "aevalsrc=0.025*(sin(2*PI*110*t)+"
    "sin(2*PI*164.81*t)+sin(2*PI*220*t)+"
    "0.5*sin(2*PI*329.63*t)):s=44100"
)

subprocess.run([
    "ffmpeg", "-y",
    "-f", "lavfi",
    "-i", musica,
    "-t", str(duracion),
    "-c:a", "pcm_s16le",
    "videos/musica.wav"
], check=True)

# MEZCLAR VOZ Y MUSICA
subprocess.run([
    "ffmpeg", "-y",
    "-i", "videos/voz.mp3",
    "-i", "videos/musica.wav",
    "-filter_complex",
    "[0:a]volume=1.0[voz];"
    "[1:a]volume=0.15[musica];"
    "[voz][musica]amix=inputs=2:duration=first[audio]",
    "-map", "[audio]",
    "-c:a", "aac",
    "-b:a", "192k",
    "videos/audio_final.m4a"
], check=True)

# VIDEO FINAL
subprocess.run([
    "ffmpeg", "-y",
    "-i", "videos/imagen.mp4",
    "-i", "videos/audio_final.m4a",
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac",
    "-shortest",
    "-movflags", "+faststart",
    "videos/video.mp4"
], check=True)

print("CODIGO DEL EXITO: VIDEO CREADO CORRECTAMENTE")
