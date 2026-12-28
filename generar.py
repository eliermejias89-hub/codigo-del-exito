
import os
import subprocess
from datetime import date
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

# Código del Éxito
os.makedirs("videos", exist_ok=True)

mensajes = [
    "No esperes el momento perfecto. Empieza hoy y construye tu propio éxito.",
    "Cada pequeño esfuerzo de hoy te acerca a la vida que deseas mañana.",
    "No tengas miedo de comenzar desde cero. Ten miedo de quedarte donde estás.",
    "El éxito pertenece a quienes nunca dejan de intentarlo.",
    "Trabaja en silencio y deja que tus resultados hablen por ti."
]

mensaje = mensajes[date.today().toordinal() % len(mensajes)]

# Crear narración en español
voz = gTTS(mensaje, lang="es")
voz.save("voz.mp3")

# Crear imagen vertical para YouTube Shorts
img = Image.new("RGB", (1080, 1920), (12, 18, 40))
dibujo = ImageDraw.Draw(img)

fuente = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 65
)

dibujo.text(
    (540, 250),
    "CÓDIGO DEL ÉXITO",
    font=fuente,
    fill=(255, 210, 70),
    anchor="mm"
)

dibujo.multiline_text(
    (540, 900),
    mensaje,
    font=fuente,
    fill="white",
    anchor="mm",
    align="center",
    spacing=30
)

img.save("fondo.png")

# Crear vídeo con narración
subprocess.run([
    "ffmpeg", "-y",
    "-loop", "1",
    "-i", "fondo.png",
    "-i", "voz.mp3",
    "-c:v", "libx264",
    "-tune", "stillimage",
    "-c:a", "aac",
    "-pix_fmt", "yuv420p",
    "-shortest",
    "-vf", "scale=1080:1920",
    "videos/video.mp4"
], check=True)

print("Vídeo creado correctamente.")
