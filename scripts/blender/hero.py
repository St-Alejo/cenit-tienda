"""Clip del hero: el iPhone 17 Pro flota, gira 360° y pasa de naranja a azul, a plata y vuelve a naranja.
192 fotogramas a 24 fps (8 s) en bucle perfecto: el fotograma 192 sería igual al 0.

  blender -b -P scripts/blender/hero.py -- --render l|p
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib  # noqa: E402

import estudio as E  # noqa: E402
import iphone  # noqa: E402

importlib.reload(iphone)

TOTAL = 192
# Tramos de color: (fotograma, color). Entre dos claves con colores distintos hay fundido.
# Los fundidos naranja→azul y plata→naranja caen cuando el teléfono está de canto (fotogramas ~40 y ~148),
# así la mezcla no se ve; azul→plata pasa de espaldas, por grises azulados.
TRAMOS = [(0, "naranja"), (31, "naranja"), (39, "azul"), (76, "azul"), (89, "plata"), (127, "plata"), (135, "naranja"), (TOTAL, "naranja")]
# Materiales teñidos y la parte de COLORES de la que sale su color.
TENIDOS = {"Aluminio": 0, "AluMeseta": 1, "AluPulido": 0, "Logo": 0, "VidrioTrasero": 0}
FACTOR = {"Logo": 0.95, "VidrioTrasero": 0.62}


def driver(obj, ruta, indice, expr):
    d = obj.driver_add(ruta, indice).driver
    d.type = "SCRIPTED"
    d.expression = expr


def animar_color():
    for nombre, parte in TENIDOS.items():
        m = bpy.data.materials[nombre]
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        sock = p.inputs["Base Color"]
        for f, c in TRAMOS:
            rgb = iphone.COLORES[c][parte]
            k = FACTOR.get(nombre, 1.0)
            sock.default_value = (*(v * k for v in rgb), 1)
            sock.keyframe_insert("default_value", frame=f)


def construir(v="l"):
    iphone.construir("naranja")
    s = bpy.context.scene
    s.frame_start, s.frame_end = 0, TOTAL - 1
    s.render.fps = 24
    raiz = bpy.data.objects["Telefono"]
    cam = bpy.data.objects["Camara"]
    mira = bpy.data.objects["Mira"]
    for o in (raiz, cam, mira):
        o.animation_data_clear()
    cam.constraints.clear()
    # Giro continuo y un balanceo leve: expresiones simples (no necesitan ejecutar Python).
    raiz.rotation_euler = (0, 0, 0)
    driver(raiz, "rotation_euler", 2, f"-0.42 - frame * 2 * pi / {TOTAL}")
    driver(raiz, "rotation_euler", 0, f"0.07 * sin(frame * 2 * pi / {TOTAL})")
    driver(raiz, "rotation_euler", 1, f"-0.09 + 0.05 * cos(frame * 4 * pi / {TOTAL})")
    driver(raiz, "location", 2, f"0.35 * sin(frame * 4 * pi / {TOTAL})")
    if v == "p":
        s.render.resolution_x, s.render.resolution_y = 720, 1280
        raiz.location.x = 0
        cam.location = (0, -78, 3)
        E.apuntar(cam, (0, 0, -4.6))
        cam.data.lens = 96
    else:
        s.render.resolution_x, s.render.resolution_y = 1600, 900
        raiz.location.x = 7.6
        cam.location = (0, -80, 3)
        E.apuntar(cam, (0, 0, 0))
        cam.data.lens = 85
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = (cam.location - raiz.location).length
    cam.data.dof.aperture_fstop = 5.6
    animar_color()
    # Interpolación suave en los fundidos de color.
    for m in bpy.data.materials:
        ad = m.node_tree.animation_data if m.node_tree else None
        if ad and ad.action:
            for fc in iphone_fcurves(ad.action):
                for k in fc.keyframe_points:
                    k.interpolation = "BEZIER"
                    k.easing = "EASE_IN_OUT"
                    k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"


def iphone_fcurves(accion):
    try:
        return list(accion.fcurves)
    except AttributeError:
        curvas = []
        for capa in accion.layers:
            for tira in capa.strips:
                for bolsa in tira.channelbags:
                    curvas += list(bolsa.fcurves)
        return curvas


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    v = argv[argv.index("--render") + 1] if "--render" in argv else "l"
    construir(v)
    if "--prueba" in argv:
        s = bpy.context.scene
        s.render.resolution_percentage = 50
        s.cycles.samples = 48
        carpeta = os.path.join(E.RAIZ, "assets", "render", "hero-prueba", v)
        os.makedirs(carpeta, exist_ok=True)
        for f in (0, 36, 70, 108, 142, 180):
            s.frame_set(f)
            s.render.filepath = os.path.join(carpeta, f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    elif "--render" in argv:
        carpeta = os.path.join(E.RAIZ, "assets", "render", "hero", v)
        os.makedirs(carpeta, exist_ok=True)
        bpy.context.scene.render.filepath = os.path.join(carpeta, "")
        bpy.ops.render.render(animation=True)
