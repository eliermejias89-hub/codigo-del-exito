
import os
import math
import asyncio
import subprocess
from PIL import Image, ImageDraw
import edge_tts

os.makedirs("videos", exist_ok=True)

W, H = 720, 1280
FPS = 15
VOZ = "es-MX-JorgeNeural"

HISTORIA = """
Había una vez un niño llamado Lucas que soñaba con aprender
a montar en bicicleta.

Una mañana salió al parque con su mejor amigo, Toby,
un perrito juguetón y muy cariñoso.

Lucas intentó pedalear, pero perdió el equilibrio
y terminó sentado en el césped.

Lucas dijo: ¡No puedo hacerlo, Toby!

Toby se acercó moviendo su colita y ladró alegremente.

Lucas sonrió. Tienes razón, Toby.
Voy a intentarlo otra vez.

Respiró profundamente, subió a su bicicleta
y comenzó a pedalear.

Esta vez consiguió avanzar.
¡Lo estaba logrando!

Toby corría feliz a su lado.

Lucas gritó: ¡Lo conseguí, Toby!

Y aquel día Lucas aprendió algo muy importante:
no importa cuántas veces te caigas,
lo importante es levantarte y volver a intentarlo.

Fin.
"""

def ejecutar(cmd):
    subprocess.run(cmd, check=True)

async def crear_voz():
    tts = edge_tts.Communicate(HISTORIA, VOZ, rate="+0%")
    await tts.save("videos/voz.mp3")

def duracion_audio():
    resultado = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        "videos/voz.mp3"
    ])
    return float(resultado)

def fondo(d, t):
    d.rectangle((0, 0, W, H), fill="#76C9FF")

    # Sol
    d.ellipse((520, 90, 650, 220), fill="#FFE66D")

    # Nubes
    for x, y in [(100, 160), (400, 260), (600, 350)]:
        d.ellipse((x, y, x+100, y+55), fill="white")
        d.ellipse((x+35, y-20, x+125, y+55), fill="white")

    # Montañas y árboles
    d.polygon([(0, 680), (200, 390), (420, 680)], fill="#83C878")
    d.polygon([(300, 680), (520, 420), (720, 680)], fill="#69B86D")

    # Parque
    d.rectangle((0, 650, W, H), fill="#75C85D")
    d.rectangle((0, 850, W, H), fill="#A9D77A")

    for x in [60, 650]:
        d.rectangle((x, 440, x+35, 800), fill="#86502D")
        d.ellipse((x-70, 350, x+110, 550), fill="#238C4B")

    # Camino
    d.polygon([(240, H), (480, H), (410, 700), (310, 700)],
              fill="#D8BB91")

def bicicleta(d, x, y):
    d.ellipse((x, y, x+105, y+105), outline="#273B62", width=9)
    d.ellipse((x+145, y, x+250, y+105), outline="#273B62", width=9)

    d.line([(x+50, y+50), (x+120, y+50),
            (x+190, y+50), (x+50, y+50)],
           fill="#E33D42", width=9)

    d.line([(x+50, y+50), (x+105, y-25),
            (x+145, y+50)], fill="#E33D42", width=9)

    d.line([(x+190, y+50), (x+170, y-25)],
           fill="#222222", width=8)

def lucas(d, x, y, t, feliz=True):
    # Piernas animadas
    paso = math.sin(t * 8) * 20

    d.line((x-20, y+250, x-35+paso, y+340),
           fill="#24549B", width=35)
    d.line((x+20, y+250, x+35-paso, y+340),
           fill="#24549B", width=35)

    # Zapatillas
    d.ellipse((x-75+paso, y+320, x-15+paso, y+355),
              fill="#E43D36")
    d.ellipse((x+10-paso, y+320, x+70-paso, y+355),
              fill="#E43D36")

    # Cuerpo
    d.rounded_rectangle((x-65, y+100, x+65, y+270),
                        radius=35, fill="#E94135")

    # Estrella de la camiseta
    d.polygon([
        (x, y+140), (x+12, y+165),
        (x+40, y+165), (x+18, y+185),
        (x+27, y+215), (x, y+195),
        (x-27, y+215), (x-18, y+185),
        (x-40, y+165), (x-12, y+165)
    ], fill="#FFD83D")

    # Brazos
    brazo = math.sin(t * 6) * 15
    d.line((x-55, y+130, x-100, y+190+brazo),
           fill="#E7A16C", width=25)
    d.line((x+55, y+130, x+100, y+180-brazo),
           fill="#E7A16C", width=25)

    # Cabeza
    d.ellipse((x-75, y-25, x+75, y+120), fill="#F2B77E")

    # Pelo
    d.ellipse((x-75, y-40, x+75, y+45), fill="#56301F")
    d.ellipse((x-80, y-20, x-25, y+45), fill="#56301F")
    d.ellipse((x+15, y-35, x+70, y+35), fill="#56301F")

    # Ojos
    d.ellipse((x-45, y+35, x-15, y+70), fill="white")
    d.ellipse((x+15, y+35, x+45, y+70), fill="white")
    d.ellipse((x-35, y+43, x-20, y+65), fill="#35251C")
    d.ellipse((x+20, y+43, x+35, y+65), fill="#35251C")

    # Sonrisa
    d.arc((x-30, y+55, x+30, y+100),
          0, 180, fill="#7A291E", width=5)

def toby(d, x, y, t):
    salto = abs(math.sin(t * 5)) * 18

    # Cuerpo
    d.ellipse((x-65, y+65-salto, x+75, y+170-salto),
              fill="#B9783F")

    # Patas
    for px in [x-40, x+40]:
        d.line((px, y+135-salto, px, y+205-salto),
               fill="#B9783F", width=22)

    # Cabeza
    d.ellipse((x-60, y-25-salto, x+65, y+100-salto),
              fill="#C8874D")

    # Hocico
    d.ellipse((x-30, y+35-salto, x+45, y+80-salto),
              fill="#FFF0D8")

    # Orejas
    d.ellipse((x-75, y-5-salto, x-35, y+70-salto),
              fill="#8B542F")
    d.ellipse((x+35, y-5-salto, x+75, y+70-salto),
              fill="#8B542F")

    # Ojos y nariz
    d.ellipse((x-30, y+15-salto, x-10, y+40-salto),
              fill="#241B18")
    d.ellipse((x+15, y+15-salto, x+35, y+40-salto),
              fill="#241B18")
    d.ellipse((x+3, y+45-salto, x+25, y+62-salto),
              fill="#241B18")

    # Collar
    d.arc((x-55, y+50-salto, x+60, y+130-salto),
          0, 180, fill="#E43A42", width=12)

def crear_frame(t, total):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)

    fondo(d, t)

    progreso = t / total

    # Escenas de la historia
    if progreso < 0.30:
        x = 280
        bicicleta(d, 340, 800)
        lucas(d, x, 620, t)
        toby(d, 510, 860, t)

    elif progreso < 0.55:
        lucas(d, 280, 720, t)
        toby(d, 500, 880, t)

    else:
        desplazamiento = min(100, (progreso-0.55)*250)
        bicicleta(d, 340+desplazamiento, 800)
        lucas(d, 280+desplazamiento, 600, t)
        toby(d, 500+desplazamiento, 850, t)

    return img

def crear_video():
    duracion = duracion_audio()
    total_frames = math.ceil(duracion * FPS)

    proceso = subprocess.Popen([
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-i", "videos/voz.mp3",
        "-map", "0:v",
        "-map", "1:a",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        "videos/video.mp4"
    ], stdin=subprocess.PIPE)

    try:
        for i in range(total_frames):
            t = i / FPS
            frame = crear_frame(t, duracion)
            proceso.stdin.write(frame.tobytes())

            if i % FPS == 0:
                print("Animando:", round(t, 1), "segundos")

        proceso.stdin.close()
        proceso.wait()

        if proceso.returncode != 0:
            raise RuntimeError("Error al montar el vídeo")

    except Exception:
        proceso.kill()
        raise

def principal():
    print("CREANDO HISTORIA...")
    asyncio.run(crear_voz())

    print("ANIMANDO A LUCAS Y TOBY...")
    crear_video()

    print("VIDEO TERMINADO: videos/video.mp4")

if __name__ == "__main__":
    principal()
