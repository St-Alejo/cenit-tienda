"""Render de prueba: construye una escena y pinta unos fotogramas a baja calidad.

En el MCP: runpy.run_path(prueba.py, init_globals={"MODULO": "airpods", "FRAMES": [1, 60], "SALIDA": ruta, "V": "l"})
"""
import os
import runpy
import sys

import bpy

aqui = os.path.dirname(os.path.abspath(__file__))
MODULO = globals().get("MODULO", "airpods")
FRAMES = globals().get("FRAMES", [1])
SALIDA = globals().get("SALIDA", os.path.join(aqui, "..", "..", "assets", "render", "_prueba"))
V = globals().get("V", "l")
CONSTRUIR = globals().get("CONSTRUIR", True)

sys.argv = ["blender"]
mod = runpy.run_path(os.path.join(aqui, f"{MODULO}.py"), run_name="__main__" if CONSTRUIR else "modulo")
mod["variante"](V)
s = bpy.context.scene
s.cycles.samples = 32
s.render.resolution_percentage = 50
os.makedirs(SALIDA, exist_ok=True)
for f in FRAMES:
    s.frame_set(f)
    s.render.filepath = os.path.join(SALIDA, f"{MODULO}_{V}_{f:03d}.png")
    bpy.ops.render.render(write_still=True)
s.render.resolution_percentage = 100
s.cycles.samples = 128
