
import os
import subprocess
import asyncio
import textwrap
from datetime import date
import edge_tts
from PIL import Image, ImageDraw, ImageFont

os.makedirs("videos", exist_ok=True)

mensajes = [
    """El éxito no llega por casualidad. Cada día tienes una nueva oportunidad para cambiar tu historia. No importa cuántas veces hayas caído, lo importante es levantarte y seguir luchando. Trabaja por tus sueños incluso cuando nadie crea en ti. Recuerda que las grandes victorias comienzan con pequeños pasos. No abandones hoy aquello por lo que tanto has luchado. Tu futuro depende de las decisiones que tomes ahora. Cree en ti, mantén la disciplina y demuestra de lo que eres capaz. El momento de comenzar es ahora.""",

    """Nunca permitas que tus circunstancias decidan hasta dónde puedes llegar. Tal vez hoy no tengas todo lo que deseas, pero tienes algo muy valioso: la oportunidad de empezar. Levántate con determinación, trabaja con disciplina y aprende de cada error. Las personas que alcanzan grandes cosas no son las que nunca fracasan, sino las que nunca se rinden. Construye tu futuro con esfuerzo, paciencia y valentía. Recuerda: tu historia todavía se está escribiendo."""
]

mensaje = mensajes[date.today().toordinal() % len(mensajes)]

async def crear_voz():
    voz = edge_tts.Communicate(
        mensaje,
        "es-MX-JorgeNeural",
        rate="-5%"
    )
    await voz.save("voz.mp3")

asyncio.run(crear_voz())

img = Image.new("RGB", (1080, 1920), (12, 18, 40))
dibujo = ImageDraw.Draw(img)

fuente_titulo = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 65
)
fuente_texto = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 42
)

dibujo.text(
    (540, 250),
    "CODIGO DEL EXITO",
    font=fuente_titulo,
    fill=(255, 210, 70),
    anchor="mm"
)

lineas = textwrap.fill(mensaje, width=32)

dibujo.multiline_text(
    (540, 950),
    lineas,
    font=fuente_texto,
    fill="white",
    anchor="mm",
    align="center",
    spacing=30
)

img.save("fondo.png")

subprocess.run([
    "ffmpeg", "-y",
    "-loop", "1",
    "-i", "fondo.png",
    "-i", "voz.mp3",
    "-c:v", "libx264",
    "-tune", "stillimage",
    "-c:a", "aac",
    "-b:a", "192k",
    "-pix_fmt", "yuv420p",
    "-shortest",
    "-vf", "scale=1080:1920",
    "videos/video.mp4"
], check=True)

print("Video profesional creado correctamente.")
