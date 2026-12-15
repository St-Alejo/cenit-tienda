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
    "naranja": ((0.95, 0.17, 0.018), (0.95, 0.17, 0.018), 0.22),
    "azul": ((0.04, 0.07, 0.17), (0.04, 0.07, 0.17), 0.22),
    "plata": ((0.88, 0.88, 0.87), (0.88, 0.88, 0.87), 0.2),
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


def mat_anodizado(nombre, color, rug, escala=900.0, fuerza=0.015):
    """Aluminio anodizado: metal teñido con microrrugosidad de granallado (ruido fino en el relieve)."""
    m = E.principled(nombre, color, rug, 1.0)
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ruido = nt.nodes.new("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = escala
    ruido.inputs["Detail"].default_value = 2.0
    relieve = nt.nodes.new("ShaderNodeBump")
    relieve.inputs["Strength"].default_value = fuerza
    nt.links.new(ruido.outputs["Fac"], relieve.inputs["Height"])
    nt.links.new(relieve.outputs["Normal"], p.inputs["Normal"])
    return m


def curva_plana(nombre, pts, escala, res=24):
    cu = bpy.data.curves.new(nombre, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.resolution_u = res
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, (x, y) in zip(sp.bezier_points, pts):
        bp.co = (x * escala, y * escala, 0)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = True
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    return o


# Silueta del logo en unidades de su ancho (1 = ancho del cuerpo de la manzana).
LOGO_CUERPO = [(0, 0.05), (-0.2, 0.0), (-0.4, 0.16), (-0.5, 0.43), (-0.45, 0.67), (-0.27, 0.79), (-0.1, 0.775),
               (0, 0.76), (0.1, 0.775), (0.25, 0.80), (0.40, 0.74), (0.47, 0.69), (0.37, 0.56), (0.35, 0.42),
               (0.43, 0.28), (0.5, 0.23), (0.42, 0.1), (0.21, 0.0)]
LOGO_HOJA = [(0.0, 0.83), (0.035, 0.98), (0.12, 1.09), (0.25, 1.15), (0.235, 1.01), (0.15, 0.89)]


def logo(nombre, ancho, y, z, mat, raiz):
    """Logo en la espalda (normal hacia +Y). En la vista trasera +X queda a la izquierda,
    así que la silueta se refleja en X para que el mordisco quede a la derecha."""
    piezas = []
    for parte, pts in (("cuerpo", LOGO_CUERPO), ("hoja", LOGO_HOJA)):
        o = curva_plana(f"{nombre}-{parte}", [(-x, yy) for x, yy in pts], ancho)
        o.data.extrude = 0.004
        o.rotation_euler = (math.radians(-90), 0, 0)
        o.location = (0, y, z - 0.6 * ancho)
        o.data.materials.append(mat)
        o.parent = raiz
        piezas.append(o)
    return piezas


def construir(color="naranja"):
    E.limpiar()
    E.motor(muestras=128)
    E.mundo("studio_small_03", fuerza=0.55, giro=math.radians(110))
    base, meseta_c, rug = COLORES[color]
    vidrio = tuple(c * 0.7 for c in base)
    M = {
        "alu": mat_anodizado("Aluminio", base, rug),
        "alu_meseta": mat_anodizado("AluMeseta", meseta_c, rug),
        "alu_pulido": E.principled("AluPulido", base, 0.12, 1.0),
        # Ventana trasera de vidrio esmerilado (Ceramic Shield), del mismo tono que el aluminio.
        "vidrio_tras": E.principled("VidrioTrasero", vidrio, 0.42, 0.35, **{"Specular IOR Level": 0.35}),
        "logo": E.principled("Logo", base, 0.26, 1.0),
        "marco": E.principled("MarcoNegro", (0.005, 0.005, 0.006), 0.2),
        "cristal": E.principled("CristalLente", (0.002, 0.002, 0.003), 0.015, 0.0, **{"Coat Weight": 1.0, "IOR": 1.76}),
        "barril": E.principled("Barril", (0.035, 0.035, 0.04), 0.35, 1.0),
        "elemento": E.principled("Elemento", (0.004, 0.004, 0.012), 0.04, 0.0, **{"Thin Film Thickness": 520.0, "Thin Film IOR": 1.38, "Coat Weight": 1.0}),
        "nucleo": E.principled("Nucleo", (0.002, 0.002, 0.004), 0.02, 0.0, **{"Thin Film Thickness": 300.0, "Thin Film IOR": 1.45}),
        "flash": E.principled("Flash", (0.92, 0.86, 0.66), 0.45, 0.0, **{"Subsurface Weight": 0.3}),
        "pantalla": mat_pantalla(),
    }
    if color == "naranja":
        # El naranja viraba a salmón cuando la espalda reflejaba las tiras blancas: el especular
        # teñido conserva el color en los ángulos rasantes y el vidrio va un punto más saturado.
        for k in ("alu", "alu_meseta", "alu_pulido", "logo", "vidrio_tras"):
            p = next(n for n in M[k].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            p.inputs["Specular Tint"].default_value = (*base, 1.0)
        p = next(n for n in M["vidrio_tras"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value = (0.62, 0.1, 0.008, 1.0)
    raiz = E.vacio("Telefono")

    # Unibody de aluminio con cantos redondeados.
    cuerpo = cuerpo_redondeado("Cuerpo", ANCHO, GROSOR, ALTO, R_ESQ, 0.3)
    E.asignar(cuerpo, M["alu"])
    cuerpo.parent = raiz

    # Frente: vidrio negro, pantalla y Dynamic Island.
    frente = plano_redondeado("Frente", ANCHO - 0.24, ALTO - 0.24, R_ESQ - 0.1, -GROSOR / 2 - 0.004)
    E.asignar(frente, M["marco"])
    frente.parent = raiz
    pant = plano_redondeado("Pantalla", ANCHO - 0.5, ALTO - 0.5, R_ESQ - 0.22, -GROSOR / 2 - 0.006)
    E.asignar(pant, M["pantalla"])
    pant.parent = raiz
    isla = plano_redondeado("Isla", 1.95, 0.58, 0.285, -GROSOR / 2 - 0.009, seg=12)
    isla.location.z = ALTO / 2 - 0.85
    E.asignar(isla, M["marco"])
    isla.parent = raiz

    # Meseta de cámaras de lado a lado: continúa los costados del unibody.
    alto_meseta = 4.1
    zc = ALTO / 2 - alto_meseta / 2
    # Es la parte alta de un cuerpo igual al del teléfono, cortada en horizontal: arriba sigue las
    # esquinas del unibody y abajo termina en un borde recto que llega a los dos costados.
    meseta = cuerpo_redondeado("Meseta", ANCHO + 0.004, 0.5, ALTO + 0.002, R_ESQ, 0.1, seg=18)
    E.cortar(meseta, ALTO / 2 - alto_meseta, "arriba")
    bv = meseta.modifiers.new("Canto", "BEVEL")
    bv.width = 0.05
    bv.segments = 4
    bv.limit_method = "ANGLE"
    meseta.location = (0, GROSOR / 2 - 0.13, 0)
    E.asignar(meseta, M["alu_meseta"])
    meseta.parent = raiz
    y_meseta = GROSOR / 2 + 0.12

    # Ventana de vidrio bajo la meseta, con el logo.
    z_sup, z_inf = ALTO / 2 - alto_meseta - 0.42, -ALTO / 2 + 0.5
    ventana = plano_redondeado("Ventana", ANCHO - 0.86, z_sup - z_inf, 0.85, GROSOR / 2 + 0.003)
    ventana.location.z = (z_sup + z_inf) / 2
    E.asignar(ventana, M["vidrio_tras"])
    ventana.parent = raiz
    logo("Logo", 1.45, GROSOR / 2 + 0.0035, -1.0, M["logo"], raiz)

    # Lentes: triángulo a la izquierda (vista trasera); flash, LiDAR y micrófono a la derecha.
    def disco(nombre, x, z, r, prof, y0, mat, bisel=0.03, vert=96):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=prof, vertices=vert, location=(x, y0 + prof / 2, z),
                                            rotation=(math.radians(90), 0, 0))
        c = bpy.context.object
        c.name = nombre
        if bisel:
            bv = c.modifiers.new("B", "BEVEL")
            bv.width = bisel
            bv.segments = 5
            bv.limit_method = "ANGLE"
        E.suave(c, 35)
        E.asignar(c, mat)
        c.parent = raiz
        return c

    for i, (x, z) in enumerate(((1.98, zc + 0.86), (1.98, zc - 0.86), (0.5, zc))):
        disco(f"L{i}-aro", x, z, 0.80, 0.13, y_meseta - 0.01, M["alu_pulido"], 0.04)
        disco(f"L{i}-cristal", x, z, 0.72, 0.03, y_meseta + 0.12, M["cristal"], 0.01)
        disco(f"L{i}-barril", x, z, 0.5, 0.008, y_meseta + 0.15, M["barril"], 0)
        disco(f"L{i}-elemento", x, z, 0.4, 0.012, y_meseta + 0.152, M["elemento"], 0.006)
        disco(f"L{i}-nucleo", x, z, 0.17, 0.016, y_meseta + 0.158, M["nucleo"], 0.006)
    disco("Flash", -1.98, zc + 0.86, 0.36, 0.03, y_meseta, M["flash"], 0.012)
    disco("LiDAR", -1.98, zc - 0.86, 0.36, 0.03, y_meseta, M["cristal"], 0.012)
    disco("Micro", -1.98, zc, 0.07, 0.004, y_meseta, M["marco"], 0, 32)

    # Botones laterales.
    for nombre, x, z, largo in (
        ("Encendido", ANCHO / 2, 2.6, 1.9), ("ControlCamara", ANCHO / 2, -2.2, 1.6),
        ("Accion", -ANCHO / 2, 4.0, 0.75), ("VolArriba", -ANCHO / 2, 2.55, 1.35), ("VolAbajo", -ANCHO / 2, 1.0, 1.35),
    ):
        b = E.caja_redondeada(nombre, (0.12, 0.34, largo), 0.05, segmentos=6)
        b.location = (x + (0.05 if x > 0 else -0.05), 0, z)
        E.asignar(b, M["alu"] if nombre != "ControlCamara" else M["cristal"])
        b.parent = raiz

    # Luces: contornos largos para que el aluminio dibuje su silueta sobre negro.
    E.luz_area("Clave", (-20, -22, 22), (0, 0, 0), 9000, (24, 24))
    E.luz_area("Tira I", (-24, 10, 2), (0, 0, 0), 7000, (4, 50), color=(1.0, 0.92, 0.85))
    E.luz_area("Tira D", (24, 8, 6), (0, 0, 0), 6500, (4, 50), color=(0.9, 0.95, 1.0))
    E.luz_area("Contra", (0, 30, 14), (0, 0, 0), 4000, (40, 8))
    E.luz_area("Relleno", (10, -30, -6), (0, 0, 0), 1200, (30, 30))
    # Recortes traseros: tiras estrechas que dibujan un brillo marcado en los cantos de aluminio.
    E.luz_area("Recorte I", (-22, 26, 4), (0, 0, 0), 9000, (3, 40), color=(1.0, 0.95, 0.9))
    E.luz_area("Recorte D", (22, 26, 4), (0, 0, 0), 9000, (3, 40), color=(0.92, 0.96, 1.0))
    cam = E.camara((0, -62, 4), (0, 0, 0), focal=85)
    animar(raiz, cam)
    if color == "naranja":
        # Al salir del acercamiento la espalda refleja de lleno la tira izquierda y el estudio HDRI,
        # y el naranja se lava a melocotón: ambos bajan mientras dura ese ángulo.
        tira = bpy.data.lights["Tira I"]
        fondo = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        f0 = fondo.inputs["Strength"].default_value
        for f, e, m in ((108, 7000, 1.0), (124, 1000, 0.25), (150, 1000, 0.25), (166, 7000, 1.0)):
            tira.energy = e
            tira.keyframe_insert("energy", frame=f)
            fondo.inputs["Strength"].default_value = f0 * m
            fondo.inputs["Strength"].keyframe_insert("default_value", frame=f)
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
    # Profundidad de campo leve, enfocada en el punto que mira la cámara.
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = mira
    cam.data.dof.aperture_fstop = 4.0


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
