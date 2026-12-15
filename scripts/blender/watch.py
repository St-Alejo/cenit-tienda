"""Secuencia «watch»: el reloj de frente; la correa deportiva sale deslizándose por el canal,
entra la tejida y luego la de eslabones. 160 fotogramas. Unidades en cm.

  blender -b -P scripts/blender/watch.py -- --render l|p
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

TOTAL = 160
ALTO, ANCHO, GROSOR = 4.6, 3.9, 0.97
ANCHO_CORREA = 2.4
LARGO = 6.2  # cada mitad de correa
SALIDA = 13.0


def caja_reloj(M):
    # Caja: losa con esquinas muy redondeadas y cantos suaves (mismo método que el iPhone).
    import iphone as I

    importlib.reload(I)
    caja = I.cuerpo_redondeado("Caja", ANCHO, GROSOR, ALTO, 1.05, 0.38, seg=20)
    E.asignar(caja, M["titanio"])
    # Ranuras de las correas en los cantos de arriba y abajo de la caja.
    for z in (ALTO / 2 - 0.02, -ALTO / 2 + 0.02):
        ran = E.caja_redondeada("Ranura", (ANCHO_CORREA + 0.16, 0.36, 0.1), 0.04, segmentos=4)
        ran.location = (0, 0.06, z)
        E.booleano(caja, ran)
    # Bisel negro: vidrio negro de borde a borde bajo el cristal; la pantalla activa va dentro.
    bisel = I.plano_redondeado("Bisel", ANCHO - 0.2, ALTO - 0.2, 0.95, -GROSOR / 2 - 0.004, seg=20)
    E.asignar(bisel, M["negro"])
    # Cristal abombado: contorno redondeado extruido y escalado hacia el frente.
    vidrio = I.plano_redondeado("Cristal", ANCHO - 0.12, ALTO - 0.12, 0.98, -GROSOR / 2 - 0.02, seg=20)
    E.activar(vidrio)
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(vidrio.data)
    for v in bm.verts:
        # Domo: más adelante en el centro.
        d = (v.co.x / (ANCHO / 2)) ** 2 + (v.co.z / (ALTO / 2)) ** 2
        v.co.y -= 0.12 * max(0.0, 1 - d)
    bmesh.update_edit_mesh(vidrio.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    sub = vidrio.modifiers.new("S", "SUBSURF")
    sub.levels = sub.render_levels = 2
    E.suave(vidrio, 180)
    E.asignar(vidrio, M["cristal"])
    pantalla = I.plano_redondeado("Pantalla", ANCHO - 0.66, ALTO - 0.66, 0.72, -GROSOR / 2 - 0.006, seg=20)
    E.asignar(pantalla, M["esfera"])

    # Esfera: anillo de progreso naranja y hora.
    bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.09, major_segments=128, minor_segments=12,
                                     location=(0, -GROSOR / 2 - 0.03, -0.35), rotation=(math.radians(90), 0, 0))
    anillo = bpy.context.object
    anillo.name = "Anillo"
    anillo.scale = (1, 1, 0.12)
    E.asignar(anillo, M["anillo_fondo"])
    bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.095, major_segments=128, minor_segments=12,
                                     location=(0, -GROSOR / 2 - 0.035, -0.35), rotation=(math.radians(90), 0, 0))
    arco = bpy.context.object
    arco.name = "Arco"
    arco.scale = (1, 1, 0.12)
    E.activar(arco)
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(arco.data)
    borrar = [v for v in bm.verts if math.atan2(v.co.x, v.co.y) < math.radians(-60) or math.atan2(v.co.x, v.co.y) > math.radians(170)]
    bmesh.ops.delete(bm, geom=borrar, context="VERTS")
    bmesh.update_edit_mesh(arco.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    E.asignar(arco, M["anillo"])
    bpy.ops.object.text_add(location=(0, -GROSOR / 2 - 0.03, 1.05), rotation=(math.radians(90), 0, 0))
    hora = bpy.context.object
    hora.name = "Hora"
    hora.data.body = "10:09"
    hora.data.align_x = "CENTER"
    hora.data.align_y = "CENTER"
    hora.data.size = 0.78
    hora.data.extrude = 0.004
    E.asignar(hora, M["texto"])
    bpy.ops.object.text_add(location=(0, -GROSOR / 2 - 0.03, -0.35), rotation=(math.radians(90), 0, 0))
    dato = bpy.context.object
    dato.name = "Dato"
    dato.data.body = "8.420"
    dato.data.align_x = "CENTER"
    dato.data.align_y = "CENTER"
    dato.data.size = 0.36
    E.asignar(dato, M["texto_tenue"])
    # Complicaciones en las esquinas: marcan el borde de la pantalla activa frente al bisel.
    extras = []
    for cuerpo, x, z, alin, mat in (("LUN 14", -1.38, 1.72, "LEFT", M["texto_acento"]),
                                     ("24°", 1.38, 1.72, "RIGHT", M["texto_tenue"]),
                                     ("62 LPM", -1.38, -1.78, "LEFT", M["texto_tenue"]),
                                     ("86 %", 1.38, -1.78, "RIGHT", M["texto_tenue"])):
        bpy.ops.object.text_add(location=(x, -GROSOR / 2 - 0.03, z), rotation=(math.radians(90), 0, 0))
        t = bpy.context.object
        t.name = f"Comp-{cuerpo}"
        t.data.body = cuerpo
        t.data.align_x = alin
        t.data.align_y = "CENTER"
        t.data.size = 0.21
        E.asignar(t, mat)
        extras.append(t)

    # Corona digital estriada, con collar, y botón lateral plano.
    xc = ANCHO / 2
    bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=0.3, vertices=144, location=(0, 0, 0))
    corona = bpy.context.object
    corona.name = "Corona"
    E.activar(corona)
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(corona.data)
    paso = 2 * math.pi / 144
    for v in bm.verts:
        rad = math.hypot(v.co.x, v.co.y)
        if rad > 0.2:
            k = round(math.atan2(v.co.y, v.co.x) / paso)
            f = 1.0 if k % 2 == 0 else 0.93  # estrías
            v.co.x *= f
            v.co.y *= f
    bmesh.update_edit_mesh(corona.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    bv = corona.modifiers.new("B", "BEVEL")
    bv.width = 0.03
    bv.segments = 3
    bv.limit_method = "ANGLE"
    corona.location = (xc + 0.2, 0.0, 0.78)
    corona.rotation_euler = (0, math.radians(90), 0)
    E.asignar(corona, M["acero"])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.27, depth=0.12, vertices=96, location=(xc + 0.02, 0.0, 0.78), rotation=(0, math.radians(90), 0))
    collar = bpy.context.object
    collar.name = "CollarCorona"
    E.suave(collar, 30)
    E.asignar(collar, M["titanio"])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.02, vertices=96, location=(xc + 0.355, 0.0, 0.78), rotation=(0, math.radians(90), 0))
    tapa = bpy.context.object
    tapa.name = "TapaCorona"
    E.asignar(tapa, M["acero"])
    boton = E.caja_redondeada("Boton", (0.1, 0.36, 1.45), 0.05, segmentos=6)
    boton.location = (xc + 0.02, 0, -0.78)
    E.asignar(boton, M["titanio"])
    partes = [caja, bisel, vidrio, pantalla, anillo, arco, hora, dato, corona, collar, tapa, boton] + extras
    return partes


def tira(nombre, largo, ancho, grosor):
    """Cinta recta a lo largo de +Z desde z=0, para curvar después."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, largo / 2))
    o = bpy.context.object
    o.name = nombre
    o.scale = (ancho, grosor, largo)
    bpy.ops.object.transform_apply(scale=True, location=True)
    return o


def rebanar(o, largo, n=48):
    """Corta la malla en n franjas a lo largo de Z para que la curva sea suave."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for i in range(1, n):
        z = largo * i / n
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    bm.to_mesh(o.data)
    bm.free()


def curvar(o, angulo, largo):
    """Curva la cinta hacia atrás (+Y) como si rodeara la muñeca."""
    m = o.modifiers.new("Curva", "SIMPLE_DEFORM")
    m.deform_method = "BEND"
    m.deform_axis = "X"
    m.angle = angulo
    m.origin = None
    return m


def correa_lisa(nombre, mat, grosor=0.32, agujeros=False):
    t = tira(nombre, LARGO, ANCHO_CORREA, grosor)
    E.activar(t)
    bv = t.modifiers.new("Bisel", "BEVEL")
    bv.width = min(0.13, grosor * 0.45)
    bv.segments = 6
    bpy.ops.object.modifier_apply(modifier=bv.name)
    if agujeros and nombre.endswith("-B"):
        # Deportiva: la mitad larga lleva los agujeros del pasador.
        for i in range(7):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=1.0, vertices=24, location=(0, 0, 1.6 + i * 0.62),
                                                rotation=(math.radians(90), 0, 0))
            E.booleano(t, bpy.context.object)
    rebanar(t, LARGO)
    E.suave(t, 60)
    E.asignar(t, mat)
    return t


def correa_eslabones(nombre, M):
    piezas = []
    paso = 0.42
    n = int(LARGO / paso)
    for i in range(n):
        p = E.caja_redondeada(f"{nombre}-e{i}", (ANCHO_CORREA, 0.36, paso - 0.04), 0.1, segmentos=4)
        p.location = (0, 0, i * paso + paso / 2)
        piezas.append(p)
    # Ranura central para que lea como eslabón doble.
    E.activar(piezas[0])
    for p in piezas[1:]:
        p.select_set(True)
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = nombre
    bpy.ops.object.transform_apply(location=True)
    rebanar(o, LARGO, 90)
    E.suave(o, 40)
    E.asignar(o, M["acero"])
    return o


def mat_cristal():
    m = bpy.data.materials.new("Cristal")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.6
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def mat_milanesa():
    m = bpy.data.materials.new("Milanesa")
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (0.8, 0.79, 0.77, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.28
    p.inputs["Anisotropic"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 12)
    ola = nt.nodes.new("ShaderNodeTexWave")
    ola.wave_type = "BANDS"
    ola.bands_direction = "Z"
    ola.inputs["Scale"].default_value = 1.0
    ola.inputs["Distortion"].default_value = 1.2
    ola.inputs["Detail Scale"].default_value = 4.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ola.inputs["Vector"])
    nt.links.new(ola.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def mat_tejido():
    m = bpy.data.materials.new("Tejido")
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = 0.85
    p.inputs["Sheen Weight"].default_value = 0.6
    p.inputs["Sheen Roughness"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (5, 5, 5)
    ola = nt.nodes.new("ShaderNodeTexWave")
    ola.wave_type = "BANDS"
    ola.bands_direction = "DIAGONAL"
    ola.inputs["Scale"].default_value = 2.0
    ola.inputs["Distortion"].default_value = 0.4
    ola2 = nt.nodes.new("ShaderNodeTexWave")
    ola2.wave_type = "BANDS"
    ola2.bands_direction = "DIAGONAL"
    ola2.inputs["Scale"].default_value = 2.0
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (-5, 5, 5)
    mezcla = nt.nodes.new("ShaderNodeMath")
    mezcla.operation = "MULTIPLY"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.22, 0.02, 0.004, 1)
    ramp.color_ramp.elements[1].color = (0.95, 0.22, 0.05, 1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], mp2.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ola.inputs["Vector"])
    nt.links.new(mp2.outputs["Vector"], ola2.inputs["Vector"])
    nt.links.new(ola.outputs["Fac"], mezcla.inputs[0])
    nt.links.new(ola2.outputs["Fac"], mezcla.inputs[1])
    nt.links.new(mezcla.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(mezcla.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def conector(nombre, z, signo, M, grupo):
    """Conector deslizante de la correa: pieza metálica que entra en la ranura de la caja,
    con el pasador de bloqueo marcado en su cara."""
    c = E.caja_redondeada(nombre, (ANCHO_CORREA + 0.1, 0.34, 0.42), 0.1, segmentos=5)
    c.location = (0, 0.06, z + signo * 0.05)
    E.asignar(c, M["titanio"])
    c.parent = grupo
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=ANCHO_CORREA - 0.3, vertices=32,
                                        location=(0, 0.06 - 0.17, z + signo * 0.05), rotation=(0, math.radians(90), 0))
    p = bpy.context.object
    p.name = nombre + "-pasador"
    E.suave(p, 40)
    E.asignar(p, M["acero"])
    p.parent = grupo


def montar_correa(partes_fn, nombre, M):
    """Dos mitades (arriba y abajo) con su conector, unidas a un vacío que se desliza en X."""
    grupo = E.vacio(nombre)
    for lado, z0 in (("A", ALTO / 2 - 0.05), ("B", -ALTO / 2 + 0.05)):
        o = partes_fn(f"{nombre}-{lado}")
        if lado == "B":
            o.rotation_euler = (math.radians(180), 0, 0)
            bpy.ops.object.select_all(action="DESELECT")
        signo = 1 if lado == "A" else -1
        o.location = (0, 0.05, z0 + signo * 0.22)
        curvar(o, math.radians(-75 if lado == "A" else 75), LARGO)
        o.parent = grupo
        conector(f"{nombre}-{lado}-conector", z0, signo, M, grupo)
    return grupo


def construir():
    E.limpiar()
    E.motor(muestras=128)
    E.mundo("studio_small_09", fuerza=0.7, giro=math.radians(-30))
    import iphone as I

    M = {
        # Caja de aluminio anodizado plata con granallado fino, como la del iPhone.
        "titanio": I.mat_anodizado("AluminioReloj", (0.82, 0.82, 0.81), 0.26, escala=1400.0, fuerza=0.01),
        "cristal": mat_cristal(),
        "negro": E.principled("BiselNegro", (0.0015, 0.0015, 0.002), 0.08),
        # Pantalla activa: negro OLED apenas levantado para que el bisel se lea como marco.
        "esfera": E.principled("Esfera", (0.004, 0.004, 0.005), 0.3, 0.0, **{"Emission Color": (0.03, 0.032, 0.04, 1), "Emission Strength": 0.45}),
        "anillo": E.principled("Anillo", (1.0, 0.2, 0.02), 0.4, 0.0, **{"Emission Color": (1.0, 0.2, 0.02, 1), "Emission Strength": 1.1}),
        "anillo_fondo": E.principled("AnilloFondo", (0.08, 0.02, 0.005), 0.5, 0.0, **{"Emission Color": (0.3, 0.05, 0.01, 1), "Emission Strength": 0.35}),
        "texto": E.principled("Texto", (1, 1, 1), 0.4, 0.0, **{"Emission Color": (1, 0.97, 0.93, 1), "Emission Strength": 1.2}),
        "texto_tenue": E.principled("TextoTenue", (0.6, 0.6, 0.6), 0.4, 0.0, **{"Emission Color": (0.55, 0.55, 0.55, 1), "Emission Strength": 0.8}),
        "texto_acento": E.principled("TextoAcento", (1.0, 0.2, 0.02), 0.4, 0.0, **{"Emission Color": (1.0, 0.22, 0.03, 1), "Emission Strength": 1.1}),
        "silicona": E.principled("Deportiva", (0.035, 0.036, 0.04), 0.48, 0.0, **{"Sheen Weight": 0.15, "Coat Weight": 0.1}),
        "tejido": mat_tejido(),
        "acero": E.principled("Acero", (0.78, 0.77, 0.75), 0.16, 1.0),
        "milanesa": mat_milanesa(),
    }
    raiz = E.vacio("Reloj")
    for p in caja_reloj(M):
        p.parent = raiz
    correas = {
        "Deportiva": montar_correa(lambda n: correa_lisa(n, M["silicona"], agujeros=True), "Deportiva", M),
        "Tejida": montar_correa(lambda n: correa_lisa(n, M["tejido"]), "Tejida", M),
        "Eslabones": montar_correa(lambda n: correa_lisa(n, M["milanesa"], grosor=0.2), "Eslabones", M),
    }
    for g in correas.values():
        g.parent = raiz

    E.luz_area("Clave", (-16, -20, 16), (0, 0, 0), 5200, (20, 20))
    E.luz_area("Tira I", (-22, 6, 2), (0, 0, 0), 3600, (4, 40))
    E.luz_area("Tira D", (22, 4, 4), (0, 0, 0), 3200, (4, 40))
    E.luz_area("Relleno", (6, -26, -8), (0, 0, 0), 900, (26, 26))
    cam = E.camara((0, -38, 3), (0, 0, 0), focal=85)
    animar(raiz, correas, cam)
    return raiz


def animar(raiz, c, cam):
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, TOTAL
    r = math.radians
    E.clave(raiz, 1, rotation_euler=(r(8), 0, r(-24)))
    E.clave(raiz, 50, rotation_euler=(r(6), 0, r(-10)))
    E.clave(raiz, 100, rotation_euler=(r(6), 0, r(-16)))
    E.clave(raiz, TOTAL, rotation_euler=(r(6), 0, r(-8)))
    # Deportiva: sale a la derecha.
    E.clave(c["Deportiva"], 1, location=(0, 0, 0))
    E.clave(c["Deportiva"], 18, location=(0, 0, 0))
    E.clave(c["Deportiva"], 56, location=(SALIDA, 0, 0))
    # Tejida: entra por la izquierda y sale por la derecha.
    E.clave(c["Tejida"], 1, location=(-SALIDA, 0, 0))
    E.clave(c["Tejida"], 42, location=(-SALIDA, 0, 0))
    E.clave(c["Tejida"], 80, location=(0, 0, 0))
    E.clave(c["Tejida"], 98, location=(0, 0, 0))
    E.clave(c["Tejida"], 132, location=(SALIDA, 0, 0))
    # Eslabones: entran al final.
    E.clave(c["Eslabones"], 1, location=(-SALIDA, 0, 0))
    E.clave(c["Eslabones"], 118, location=(-SALIDA, 0, 0))
    E.clave(c["Eslabones"], 154, location=(0, 0, 0))
    E.suavizar_claves([raiz] + list(c.values()))


def variante(v):
    s = bpy.context.scene
    cam = bpy.data.objects["Camara"].data
    if v == "p":
        s.render.resolution_x, s.render.resolution_y = 720, 1080
        cam.lens = 70
    else:
        s.render.resolution_x, s.render.resolution_y = 1600, 900
        cam.lens = 85


if __name__ == "__main__":
    construir()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        v = argv[argv.index("--render") + 1]
        variante(v)
        carpeta = os.path.join(E.RAIZ, "assets", "render", "watch", v)
        os.makedirs(carpeta, exist_ok=True)
        bpy.context.scene.render.filepath = os.path.join(carpeta, "")
        bpy.ops.render.render(animation=True)
