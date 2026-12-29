

import os
import subprocess
import tempfile
import asyncio
import shutil
from pathlib import Path

# CONFIGURACIÓN
SALIDA = Path("videos/video.mp4")
FPS = 24
DURACION = 60
ANCHO = 720
ALTO = 1280

# Diálogo entre dos personajes
DIALOGO = [
    ("es-ES-AlvaroNeural", "A veces sentimos que avanzar es imposible."),
    ("es-ES-ElviraNeural", "Pero cada pequeño paso nos acerca a lo que queremos."),
    ("es-ES-AlvaroNeural", "Lo importante es no rendirse cuando las cosas se ponen difíciles."),
    ("es-ES-ElviraNeural", "Exactamente. Los resultados llegan cuando somos constantes."),
    ("es-ES-AlvaroNeural", "Entonces, ¿seguimos intentándolo?"),
    ("es-ES-ElviraNeural", "¡Claro que sí! Nuestro futuro empieza con lo que hacemos hoy.")
]

def ejecutar(comando):
    subprocess.run(comando, check=True)

async def crear_voces(carpeta):
    import edge_tts
    archivos = []
    for i, (voz, texto) in enumerate(DIALOGO):
        archivo = carpeta / f"voz_{i}.mp3"
        comunicacion = edge_tts.Communicate(
            text=texto,
            voice=voz,
            rate="+0%",
            volume="+0%"
        )
        await comunicacion.save(str(archivo))
        archivos.append(archivo)
    return archivos

def crear_escena(blender_script, carpeta):
    blender_script.write_text(r'''
import bpy
import math
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Formato vertical
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_end = 1440

def material(nombre, color, metal=0):
    m = bpy.data.materials.new(nombre)
    m.diffuse_color = (*color, 1)
    m.metallic = metal
    m.roughness = 0.45
    return m

piel = material("Piel natural", (0.65, 0.39, 0.25))
azul = material("Ropa azul", (0.035, 0.16, 0.35))
rojo = material("Ropa roja", (0.40, 0.055, 0.07))
oscuro = material("Cabello", (0.035, 0.025, 0.02))
blanco = material("Ojos", (0.9, 0.9, 0.85))
negro = material("Pupilas", (0.01, 0.01, 0.01))
suelo = material("Suelo", (0.045, 0.065, 0.09))
fondo = material("Fondo", (0.025, 0.045, 0.075))

def esfera(nombre, loc, escala, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, location=loc
    )
    obj = bpy.context.object
    obj.name = nombre
    obj.scale = escala
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj

def cilindro(nombre, loc, radio, profundidad, mat):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=radio, depth=profundidad, location=loc
    )
    obj = bpy.context.object
    obj.name = nombre
    obj.data.materials.append(mat)
    return obj

def personaje(nombre, x, ropa):
    # Cuerpo y cuello
    esfera(nombre+"_cuerpo", (x, 0, 1.65), (0.48, 0.30, 0.68), ropa)
    cilindro(nombre+"_cuello", (x, 0, 2.30), 0.16, 0.25, piel)

    # Cabeza
    esfera(nombre+"_cabeza", (x, 0, 2.72), (0.43, 0.36, 0.49), piel)
    esfera(nombre+"_pelo", (x, 0.01, 3.02), (0.44, 0.37, 0.22), oscuro)

    # Ojos
    for lado in [-1, 1]:
        esfera(nombre+"_ojo", (x+lado*0.15, -0.335, 2.78),
               (0.075, 0.035, 0.065), blanco)
        esfera(nombre+"_pupila", (x+lado*0.15, -0.367, 2.78),
               (0.027, 0.018, 0.035), negro)

    # Boca animada
    boca = esfera(nombre+"_boca", (x, -0.354, 2.57),
                  (0.11, 0.025, 0.025), negro)

    # Brazos
    for lado in [-1, 1]:
        brazo = esfera(nombre+"_brazo", (x+lado*0.52, 0, 1.73),
                       (0.16, 0.18, 0.48), ropa)
        brazo.rotation_euler[1] = lado * -0.25

    # Piernas
    for lado in [-1, 1]:
        esfera(nombre+"_pierna", (x+lado*0.22, 0.02, 0.68),
               (0.19, 0.21, 0.62), oscuro)

    return boca

boca1 = personaje("Personaje_A", -0.85, azul)
boca2 = personaje("Personaje_B", 0.85, rojo)

# Boca abre y cierra durante el diálogo
def animar_boca(obj, inicio, fin):
    for frame in range(inicio, fin, 8):
        obj.scale.z = 0.025
        obj.keyframe_insert(data_path="scale", frame=frame)
        obj.scale.z = 0.085
        obj.keyframe_insert(data_path="scale", frame=frame+4)

# Alternancia de conversación
for inicio, fin, boca in [
    (1, 220, boca1),
    (221, 440, boca2),
    (441, 700, boca1),
    (701, 940, boca2),
    (941, 1100, boca1),
    (1101, 1440, boca2)
]:
    animar_boca(boca, inicio, fin)

# Fondo y suelo
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
bpy.context.object.data.materials.append(suelo)

bpy.ops.mesh.primitive_plane_add(
    size=200, location=(0, 3, 5)
)
bpy.context.object.data.materials.append(fondo)

# Iluminación
def luz(nombre, loc, potencia, color, tam):
    bpy.ops.object.light_add(type='AREA', location=loc)
    obj = bpy.context.object
    obj.name = nombre
    obj.data.energy = potencia
    obj.data.color = color
    obj.data.shape = 'DISK'
    obj.data.size = tam
    obj.rotation_euler = (Vector((0, 0, 1.5))-obj.location).to_track_quat('-Z', 'Y').to_euler()

luz("Luz principal", (0, -5, 7), 1100, (0.75, 0.85, 1), 5)
luz("Luz cálida", (4, 1, 5), 850, (1, 0.55, 0.3), 4)

# Cámara vertical
bpy.ops.object.camera_add(location=(0, -9, 3.1))
cam = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 1.7))-cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 48
scene.camera = cam

scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = os.environ["VIDEO_SIN_AUDIO"]
scene.frame_start = 1
scene.frame_end = 1440
scene.render.resolution_percentage = 100
scene.world.color = (0.025, 0.025, 0.025)

bpy.ops.render.render(animation=True)
''', encoding="utf-8")

def main():
    if not shutil.which("blender"):
        raise RuntimeError("No se encuentra Blender instalado.")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("No se encuentra FFmpeg instalado.")

    SALIDA.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        carpeta = Path(tmp)
        voces = asyncio.run(crear_voces(carpeta))

        # Une las voces con pausas cortas
        lista = carpeta / "lista.txt"
        with lista.open("w", encoding="utf-8") as f:
            for voz in voces:
                f.write(f"file '{voz.as_posix()}'\n")

        audio = carpeta / "dialogo.mp3"
        ejecutar([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(lista), "-c:a", "libmp3lame", str(audio)
        ])

        # Fondo animado 3D
        script = carpeta / "escena.py"
        video = carpeta / "video_sin_audio.mp4"
        crear_escena(script, carpeta)

        entorno = os.environ.copy()
        entorno["VIDEO_SIN_AUDIO"] = str(video)

        subprocess.run([
            "blender", "-b", "--python", str(script)
        ], check=True, env=entorno)

        # Coloca el diálogo sobre la animación
        ejecutar([
            "ffmpeg", "-y",
            "-i", str(video),
            "-i", str(audio),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            str(SALIDA)
        ])

    print("VIDEO CREADO:", SALIDA)

if __name__ == "__main__":
    main()
