"""Secuencia «iphone»: el teléfono gira de frente a espalda, la cámara se acerca a los lentes,
pasa por el costado y vuelve de frente. 180 fotogramas. Unidades en cm.

  blender -b -P scripts/blender/iphone.py -- --render l|p [--color naranja|azul|plata]
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib  # noqa: E402

import estudio as E  # noqa: E402

importlib.reload(E)

TOTAL = 180
ALTO, ANCHO, GROSOR = 15.0, 7.19, 0.875
R_ESQ = 1.18

COLORES = {
    # color base del aluminio anodizado, color de la meseta (más saturado), rugosidad
    "naranja": ((0.80, 0.30, 0.09), (0.72, 0.24, 0.06), 0.34),
    "azul": ((0.07, 0.11, 0.22), (0.05, 0.08, 0.17), 0.32),
    "plata": ((0.80, 0.80, 0.79), (0.74, 0.74, 0.73), 0.30),
}


def cuerpo_redondeado(nombre, ancho, grosor, alto, r_esq, r_canto, seg=18):
    """Losa con esquinas redondeadas en el plano XZ y cantos redondeados hacia Y."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = nombre
    o.scale = (ancho, grosor, alto)
    bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.edges.ensure_lookup_table()
    # 1) Esquinas: aristas paralelas a Y.
    aristas = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().y) > 0.99]
    bmesh.ops.bevel(bm, geom=aristas, offset=r_esq, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    # 2) Cantos: perímetro de las caras frontal y trasera.
    bm.edges.ensure_lookup_table()
    cantos = [e for e in bm.edges if all(abs(abs(v.co.y) - grosor / 2) < 1e-4 for v in e.verts)
              and any(abs(f.normal.y) > 0.99 for f in e.link_faces)]
    if r_canto > 0:
        bmesh.ops.bevel(bm, geom=cantos, offset=r_canto, segments=8, profile=0.5, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(o.data)
    bm.free()
    E.suave(o, 40)
    return o


def contorno_redondeado(ancho, alto, r, seg=18):
    """Puntos (x, z) de un rectángulo redondeado, en sentido antihorario."""
    r = min(r, ancho / 2, alto / 2)
    pts = []
    for cx, cz, a0 in ((ancho / 2 - r, alto / 2 - r, 0), (-ancho / 2 + r, alto / 2 - r, 90),
                       (-ancho / 2 + r, -alto / 2 + r, 180), (ancho / 2 - r, -alto / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def plano_redondeado(nombre, ancho, alto, r, y, seg=18):
    pts = contorno_redondeado(ancho, alto, r, seg)
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    centro = bm.verts.new((0, y, 0))
    borde = [bm.verts.new((x, y, z)) for x, z in pts]
    n = len(borde)
    for i in range(n):
        # Abanico desde el centro: caras con normal hacia -Y (frente) o +Y (espalda).
        a, b = borde[i], borde[(i + 1) % n]
        bm.faces.new((centro, b, a) if y < 0 else (centro, a, b))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    me.uv_layers.new(name="UV")
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        poly.use_smooth = False
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (co.x / ancho + 0.5, co.z / alto + 0.5)
    return o


def mat_pantalla():
    m = bpy.data.materials.new("Pantalla")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    glass = nt.nodes.new("ShaderNodeBsdfPrincipled")
    glass.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1)
    glass.inputs["Roughness"].default_value = 0.03
    glass.inputs["Coat Weight"].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.15
    # Fondo de pantalla procedural: ondas cálidas sobre negro.
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.9, 1.9, 1.0)
    wave = nt.nodes.new("ShaderNodeTexNoise")
    wave.inputs["Scale"].default_value = 1.1
    wave.inputs["Detail"].default_value = 0.5
    wave.inputs["Distortion"].default_value = 0.9
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.3, (0.004, 0.002, 0.006, 1)
    e[1].position, e[1].color = 0.92, (1.0, 0.42, 0.08, 1)
    e.new(0.52).color = (0.16, 0.012, 0.02, 1)
    e.new(0.72).color = (0.75, 0.12, 0.02, 1)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mul.inputs[0])
    mul.inputs[1].default_value = 1.15
    nt.links.new(mul.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    fres = nt.nodes.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = 0.25
    nt.links.new(fres.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(em.outputs["Emission"], mix.inputs[1])
    nt.links.new(glass.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def construir(color="naranja"):
    E.limpiar()
    E.motor(muestras=128)
    E.mundo("studio_small_03", fuerza=0.55, giro=math.radians(110))
    base, meseta_c, rug = COLORES[color]
    M = {
        "alu": E.principled("Aluminio", base, rug, 1.0, **{"Anisotropic": 0.25}),
        "alu_meseta": E.principled("AluMeseta", meseta_c, rug - 0.04, 1.0),
        "vidrio_tras": E.principled("VidrioTrasero", tuple(c * 0.82 for c in base), 0.42, 0.75, **{"Coat Weight": 0.6, "Coat Roughness": 0.3}),
        "marco": E.principled("MarcoNegro", (0.005, 0.005, 0.006), 0.2),
        "lente": E.principled("Lente", (0.003, 0.003, 0.006), 0.02, 0.0, **{"Coat Weight": 1.0, "Thin Film Thickness": 380.0, "Thin Film IOR": 1.4}),
        "lente_aro": E.principled("AroLente", (0.12, 0.12, 0.13), 0.18, 1.0),
        "cristal_aro": E.principled("CristalAro", (0.03, 0.03, 0.04), 0.05, 0.0, **{"Coat Weight": 1.0}),
        "flash": E.principled("Flash", (0.9, 0.82, 0.6), 0.3, 0.0, **{"Transmission Weight": 0.5}),
        "pantalla": mat_pantalla(),
    }
    raiz = E.vacio("Telefono")

    cuerpo = cuerpo_redondeado("Cuerpo", ANCHO, GROSOR, ALTO, R_ESQ, 0.26)
    E.asignar(cuerpo, M["alu"])
    cuerpo.parent = raiz

    # Frente: vidrio negro y pantalla.
    frente = plano_redondeado("Frente", ANCHO - 0.24, ALTO - 0.24, R_ESQ - 0.1, -GROSOR / 2 - 0.004)
    E.asignar(frente, M["marco"])
    frente.parent = raiz
    pant = plano_redondeado("Pantalla", ANCHO - 0.56, ALTO - 0.56, R_ESQ - 0.24, -GROSOR / 2 - 0.006)
    E.asignar(pant, M["pantalla"])
    pant.parent = raiz
    isla = plano_redondeado("Isla", 1.95, 0.58, 0.285, -GROSOR / 2 - 0.009, seg=12)
    isla.location.z = ALTO / 2 - 0.85
    E.asignar(isla, M["marco"])
    isla.parent = raiz

    # Espalda: panel de vidrio esmerilado debajo de la meseta.
    tras = plano_redondeado("Trasera", ANCHO - 0.3, ALTO - 0.3, R_ESQ - 0.12, GROSOR / 2 + 0.003)
    E.asignar(tras, M["vidrio_tras"])
    tras.parent = raiz

    # Meseta de cámaras: barra de lado a lado arriba.
    meseta = cuerpo_redondeado("Meseta", ANCHO - 0.12, 0.24, 3.7, 1.1, 0.1, seg=14)
    meseta.location = (0, GROSOR / 2 + 0.11, ALTO / 2 - 1.91)
    E.asignar(meseta, M["alu_meseta"])
    meseta.parent = raiz

    # Lentes: triángulo a la izquierda (vista trasera) y flash + LiDAR a la derecha.
    yb = GROSOR / 2 + 0.23
    zc = ALTO / 2 - 1.91
    for i, (x, z) in enumerate(((1.95, zc + 0.78), (1.95, zc - 0.78), (0.62, zc))):
        for nombre, r, prof, mat, dy in (
            ("aro", 0.72, 0.16, "cristal_aro", 0.0),
            ("anillo", 0.6, 0.2, "lente_aro", 0.04),
            ("lente", 0.5, 0.2, "lente", 0.06),
        ):
            bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=prof, vertices=96, location=(x, yb + dy, z))
            c = bpy.context.object
            c.name = f"Lente{i}-{nombre}"
            c.rotation_euler = (math.radians(90), 0, 0)
            bv = c.modifiers.new("B", "BEVEL")
            bv.width = 0.035 if nombre != "lente" else 0.12
            bv.segments = 6
            E.suave(c, 35)
            E.asignar(c, M[mat])
            c.parent = raiz
    for x, z, r, mat in ((-2.0, zc + 0.6, 0.26, "flash"), (-2.0, zc - 0.62, 0.3, "lente")):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.06, vertices=64, location=(x, yb, z), rotation=(math.radians(90), 0, 0))
        c = bpy.context.object
        c.name = f"Sensor-{mat}"
        E.asignar(c, M[mat])
        c.parent = raiz

    # Botones laterales.
    for nombre, x, z, largo in (
        ("Encendido", ANCHO / 2, 2.6, 1.9), ("ControlCamara", ANCHO / 2, -2.2, 1.6),
        ("Accion", -ANCHO / 2, 4.0, 0.75), ("VolArriba", -ANCHO / 2, 2.55, 1.35), ("VolAbajo", -ANCHO / 2, 1.0, 1.35),
    ):
        b = E.caja_redondeada(nombre, (0.12, 0.34, largo), 0.05, segmentos=6)
        b.location = (x + (0.05 if x > 0 else -0.05), 0, z)
        E.asignar(b, M["alu"] if nombre != "ControlCamara" else M["cristal_aro"])
        b.parent = raiz

    # Luces: contornos largos para que el aluminio dibuje su silueta sobre negro.
    E.luz_area("Clave", (-20, -22, 22), (0, 0, 0), 9000, (24, 24))
    E.luz_area("Tira I", (-24, 10, 2), (0, 0, 0), 7000, (4, 50), color=(1.0, 0.92, 0.85))
    E.luz_area("Tira D", (24, 8, 6), (0, 0, 0), 6500, (4, 50), color=(0.9, 0.95, 1.0))
    E.luz_area("Contra", (0, 30, 14), (0, 0, 0), 4000, (40, 8))
    E.luz_area("Relleno", (10, -30, -6), (0, 0, 0), 1200, (30, 30))
    cam = E.camara((0, -62, 4), (0, 0, 0), focal=85)
    animar(raiz, cam)
    return raiz


def animar(raiz, cam):
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, TOTAL
    r = math.radians
    zc = ALTO / 2 - 1.91
    # Giro del teléfono.
    E.clave(raiz, 1, rotation_euler=(r(4), r(-6), r(-14)))
    E.clave(raiz, 45, rotation_euler=(r(2), r(-2), r(-90)))
    E.clave(raiz, 85, rotation_euler=(r(0), r(4), r(-172)))
    E.clave(raiz, 120, rotation_euler=(r(-4), r(6), r(-200)))
    E.clave(raiz, 150, rotation_euler=(r(0), r(0), r(-275)))
    E.clave(raiz, TOTAL, rotation_euler=(r(4), r(-6), r(-346)))
    # Cámara: plano general → acercamiento a los lentes → plano general.
    mira = E.vacio("Mira", (0, 0, 0))
    tr = cam.constraints.new("TRACK_TO")
    tr.target = mira
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    for f, pc, pm in (
        (1, (0, -100, 5), (0, 0, 0)),
        (50, (0, -96, 4), (0, 0, 0)),
        (85, (-6, -60, 10), (0, 0, 2.6)),
        (118, (-4, -36, 11), (-0.5, 0, zc + 0.3)),
        (150, (0, -88, 5), (0, 0, 0.3)),
        (TOTAL, (0, -104, 5), (0, 0, 0)),
    ):
        E.clave(cam, f, location=pc)
        E.clave(mira, f, location=pm)
    E.suavizar_claves([raiz, cam, mira])


def variante(v):
    s = bpy.context.scene
    cam = bpy.data.objects["Camara"].data
    if v == "p":
        s.render.resolution_x, s.render.resolution_y = 720, 1080
        cam.lens = 150
    else:
        s.render.resolution_x, s.render.resolution_y = 1600, 900
        cam.lens = 85


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    color = argv[argv.index("--color") + 1] if "--color" in argv else "naranja"
    construir(color)
    if "--render" in argv:
        v = argv[argv.index("--render") + 1]
        variante(v)
        carpeta = os.path.join(E.RAIZ, "assets", "render", f"iphone-{color}", v)
        os.makedirs(carpeta, exist_ok=True)
        bpy.context.scene.render.filepath = os.path.join(carpeta, "")
        bpy.ops.render.render(animation=True)
