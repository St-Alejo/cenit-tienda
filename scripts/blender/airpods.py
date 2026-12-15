"""Secuencia «airpods»: el estuche se abre, los auriculares suben, se separan y giran.

Uso dentro de Blender (MCP) o en consola:
  blender -b -P scripts/blender/airpods.py -- [--render l|p] [--prueba]
Unidades en cm. 160 fotogramas.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib  # noqa: E402

import estudio as E  # noqa: E402

importlib.reload(E)

TOTAL = 160
W, D, H = 6.06, 2.17, 4.52  # estuche
COSTURA = 0.78  # altura del corte entre base y tapa
BISAGRA = (0, D / 2 - 0.12, COSTURA)
X_BUD = 1.42


def materiales():
    return {
        "blanco": E.principled(
            "PlasticoBlanco", (0.92, 0.92, 0.905), 0.16,
            **{"Subsurface Weight": 0.12, "Subsurface Scale": 0.15, "Coat Weight": 0.35, "Coat Roughness": 0.08},
        ),
        "interior": E.principled("InteriorMate", (0.86, 0.86, 0.85), 0.42),
        "silicona": E.principled(
            "Silicona", (0.88, 0.885, 0.88), 0.55, **{"Subsurface Weight": 0.35, "Subsurface Scale": 0.2},
        ),
        "rejilla": E.principled("Rejilla", (0.015, 0.015, 0.017), 0.45, 0.6),
        "metal": E.principled("MetalBisagra", (0.8, 0.8, 0.8), 0.22, 1.0),
        "led": E.principled("Led", (0.1, 0.6, 0.25), 0.3, **{"Emission Strength": 0.0, "Emission Color": (0.2, 1.0, 0.4, 1)}),
    }


def auricular(nombre, lado, M):
    """Auricular con origen en el centro de la cabeza. lado = -1 izquierdo, +1 derecho."""
    import bpy

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.98, segments=64, ring_count=32, location=(0, 0, 0))
    cabeza = bpy.context.object
    cabeza.scale = (1.0, 0.84, 0.9)
    # Hocico inclinado hacia la almohadilla: le da la forma de gota de la cabeza.
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.56, segments=48, ring_count=24, location=(lado * -0.62, 0.1, 0.1))
    hocico = bpy.context.object
    # Tallo corto y ovalado (en los Pro mide algo menos que la cabeza), con la punta redondeada.
    bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=1.5, vertices=48, location=(lado * 0.1, -0.18, -1.32))
    tallo = bpy.context.object
    tallo.scale = (1.0, 0.74, 1.0)
    tallo.rotation_euler = (math.radians(5), math.radians(lado * -4), 0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.36, segments=48, ring_count=24, location=(lado * 0.04, -0.2, -2.05))
    pie = bpy.context.object
    pie.scale = (1.0, 0.74, 0.55)
    # Unión orgánica con remallado por vóxeles.
    E.activar(cabeza)
    tallo.select_set(True)
    hocico.select_set(True)
    pie.select_set(True)
    bpy.ops.object.join()
    cuerpo = bpy.context.object
    cuerpo.name = nombre
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    r = cuerpo.modifiers.new("Voxel", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = 0.03
    r.adaptivity = 0.0
    bpy.ops.object.modifier_apply(modifier=r.name)
    sm = cuerpo.modifiers.new("Suave", "CORRECTIVE_SMOOTH")
    sm.iterations = 12
    sm.smooth_type = "LENGTH_WEIGHTED"
    sm.use_only_smooth = True
    bpy.ops.object.modifier_apply(modifier=sm.name)
    lap = cuerpo.modifiers.new("Lap", "LAPLACIANSMOOTH")
    lap.lambda_factor = 0.6
    lap.iterations = 4
    bpy.ops.object.modifier_apply(modifier=lap.name)
    E.suave(cuerpo, 180)
    E.asignar(cuerpo, M["blanco"])

    # Almohadilla de silicona tipo hongo hacia el lado interior (+x para el izquierdo).
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=(lado * -1.12, 0.16, 0.14))
    punta = bpy.context.object
    punta.name = f"{nombre}-punta"
    punta.scale = (0.42, 0.72, 0.72)
    punta.rotation_euler = (0, 0, math.radians(lado * 14))
    sub = punta.modifiers.new("S", "SUBSURF")
    sub.levels = sub.render_levels = 2
    E.suave(punta, 180)
    E.asignar(punta, M["silicona"])
    punta.parent = cuerpo

    # Rejillas negras: arriba de la cabeza y al pie del tallo.
    for i, (pos, esc) in enumerate((((lado * 0.42, -0.5, 0.5), (0.2, 0.06, 0.11)), ((lado * 0.04, -0.2, -2.33), (0.2, 0.15, 0.05)))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16, location=pos)
        rj = bpy.context.object
        rj.name = f"{nombre}-rejilla{i}"
        rj.scale = esc
        E.suave(rj, 180)
        E.asignar(rj, M["rejilla"])
        rj.parent = cuerpo
    return cuerpo


def estuche(M):
    base = E.caja_redondeada("Base", (W, D, H), 1.02, segmentos=16)
    tapa = base.copy()
    tapa.data = base.data.copy()
    tapa.name = "Tapa"
    bpy.context.scene.collection.objects.link(tapa)
    E.cortar(base, COSTURA - 0.018, "abajo")
    E.cortar(tapa, COSTURA + 0.018, "arriba")

    # Huecos para los tallos y nidos para las cabezas.
    for lado in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=2.6, vertices=48, location=(lado * (X_BUD + 0.1), -0.18, COSTURA - 1.3))
        c = bpy.context.object
        c.scale = (1, 0.82, 1)
        E.booleano(base, c)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.06, segments=48, ring_count=24, location=(lado * X_BUD, 0.0, COSTURA + 0.05))
        s = bpy.context.object
        s.scale = (1.02, 0.86, 0.6)
        E.booleano(base, s)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24, location=(lado * X_BUD, 0.0, COSTURA - 0.05))
        s2 = bpy.context.object
        s2.scale = (1.0, 0.82, 0.45)
        E.booleano(tapa, s2)
    E.suave(base, 35)
    E.suave(tapa, 35)
    # Interior mate en las caras planas del corte.
    E.asignar(base, M["blanco"], M["interior"])
    E.asignar(tapa, M["blanco"], M["interior"])
    for o, z in ((base, COSTURA - 0.018), (tapa, COSTURA + 0.018)):
        for p in o.data.polygons:
            if abs(p.normal.z) > 0.98 and abs(p.center.z - z) < 0.3:
                p.material_index = 1
            elif p.center.z < z + 0.02 and o is base and abs(p.center.x) < W / 2 - 0.4 and p.center.z > z - 3.0 and abs(p.center.y) < D / 2 - 0.25:
                p.material_index = 1

    # Bisagra: la tapa gira alrededor de un vacío en la arista trasera.
    piv = E.vacio("Bisagra", BISAGRA)
    tapa.parent = piv
    tapa.location = (-BISAGRA[0], -BISAGRA[1], -BISAGRA[2])

    # LED frontal.
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, -D / 2 + 0.005, -0.35))
    led = bpy.context.object
    led.name = "Led"
    led.scale = (1, 0.3, 1)
    E.asignar(led, M["led"])
    return base, tapa, piv, led


def construir():
    E.limpiar()
    E.motor(muestras=128)
    E.mundo("studio_small_09", fuerza=0.75, giro=math.radians(40))
    M = materiales()

    raiz = E.vacio("Producto")
    base, tapa, piv, led = estuche(M)
    for o in (base, piv, led):
        o.parent = raiz

    buds = []
    for lado in (-1, 1):
        b = auricular(f"Auricular{'I' if lado < 0 else 'D'}", lado, M)
        ancla = E.vacio(f"Ancla{'I' if lado < 0 else 'D'}", (lado * X_BUD, 0, COSTURA + 0.08))
        ancla.parent = raiz
        b.parent = ancla
        b.location = (0, 0, 0)
        buds.append((lado, ancla, b))

    # Luces de estudio: clave suave arriba-izquierda, relleno, dos recortes traseros.
    E.luz_area("Clave", (-14, -16, 18), (0, 0, 1), 5200, (22, 22))
    E.luz_area("Relleno", (18, -12, 4), (0, 0, 1), 1400, (30, 18))
    E.luz_area("RecorteI", (-16, 14, 10), (0, 0, 1), 2600, (6, 30))
    E.luz_area("RecorteD", (16, 14, 8), (0, 0, 1), 2200, (6, 30))
    E.luz_area("Suelo", (0, -6, -16), (0, 0, 0), 600, (40, 20))

    cam = E.camara((0, -27, 6.5), (0, 0, 0.6), focal=85)
    animar(raiz, piv, led, buds, cam)
    return raiz


def animar(raiz, piv, led, buds, cam):
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, TOTAL
    s.render.fps = 30
    r = math.radians

    # Giro de presentación del conjunto.
    E.clave(raiz, 1, rotation_euler=(r(0), 0, r(-28)), location=(0, 0, 0))
    E.clave(raiz, 60, rotation_euler=(r(0), 0, r(-12)), location=(0, 0, 0.0))
    E.clave(raiz, 110, rotation_euler=(r(0), 0, r(0)), location=(0, 0, -0.2))
    E.clave(raiz, TOTAL, rotation_euler=(r(0), 0, r(8)), location=(0, 0, -0.3))

    # Tapa.
    E.clave(piv, 1, rotation_euler=(0, 0, 0))
    E.clave(piv, 22, rotation_euler=(0, 0, 0))
    E.clave(piv, 64, rotation_euler=(r(-112), 0, 0))
    E.clave(piv, TOTAL, rotation_euler=(r(-112), 0, 0))

    # LED se enciende al abrir.
    nodo = next(n for n in led.active_material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    sock = nodo.inputs["Emission Strength"]
    for f, v in ((1, 0.0), (26, 0.0), (36, 6.0), (100, 6.0), (120, 0.0)):
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)

    # Auriculares: suben, se separan y giran.
    for lado, ancla, b in buds:
        E.clave(ancla, 1, location=(lado * X_BUD, 0, COSTURA + 0.08), rotation_euler=(0, 0, 0))
        E.clave(ancla, 50, location=(lado * X_BUD, 0, COSTURA + 0.08), rotation_euler=(0, 0, 0))
        E.clave(ancla, 96, location=(lado * 2.7, -0.6, COSTURA + 4.6), rotation_euler=(r(-8), r(lado * -10), r(lado * 150)))
        E.clave(ancla, TOTAL, location=(lado * 3.05, -1.0, COSTURA + 5.0), rotation_euler=(r(-14), r(lado * -16), r(lado * 205)))

    # Cámara: se aleja a medida que suben.
    E.clave(cam, 1, location=(0, -31, 7.0))
    E.clave(cam, 50, location=(0, -32, 7.5))
    E.clave(cam, 110, location=(0, -50, 9.0))
    E.clave(cam, TOTAL, location=(0, -52, 8.5))
    objetivo = E.vacio("Mira", (0, 0, 0.4))
    tr = cam.constraints.new("TRACK_TO")
    tr.target = objetivo
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    E.clave(objetivo, 1, location=(0, 0, 0.1))
    E.clave(objetivo, 50, location=(0, 0, 0.5))
    E.clave(objetivo, 110, location=(0, 0, 2.0))
    E.clave(objetivo, TOTAL, location=(0, 0, 2.1))

    E.suavizar_claves([raiz, piv, cam, objetivo] + [a for _, a, _ in buds])


def variante(v):
    s = bpy.context.scene
    if v == "p":
        s.render.resolution_x, s.render.resolution_y = 720, 1080
        bpy.data.objects["Camara"].data.lens = 92
    else:
        s.render.resolution_x, s.render.resolution_y = 1600, 900
        bpy.data.objects["Camara"].data.lens = 85


def renderizar(v, carpeta, prueba=False):
    variante(v)
    s = bpy.context.scene
    os.makedirs(carpeta, exist_ok=True)
    s.render.filepath = os.path.join(carpeta, "")
    if prueba:
        s.cycles.samples = 48
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    construir()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        v = argv[argv.index("--render") + 1]
        carpeta = os.path.join(E.RAIZ, "assets", "render", "airpods", v)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(E.RAIZ, "assets", "airpods.blend"))
        renderizar(v, carpeta, "--prueba" in argv)
