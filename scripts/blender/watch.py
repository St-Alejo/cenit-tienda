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
    pantalla = I.plano_redondeado("Pantalla", ANCHO - 0.5, ALTO - 0.5, 0.8, -GROSOR / 2 - 0.006, seg=20)
    E.asignar(pantalla, M["negro"])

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

    # Corona digital y botón lateral.
    bpy.ops.mesh.primitive_cylinder_add(radius=0.33, depth=0.32, vertices=96, location=(ANCHO / 2 + 0.12, 0, 0.75), rotation=(0, math.radians(90), 0))
    corona = bpy.context.object
    corona.name = "Corona"
    bv = corona.modifiers.new("B", "BEVEL")
    bv.width = 0.05
    bv.segments = 4
    E.suave(corona, 30)
    E.asignar(corona, M["titanio"])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.02, vertices=48, location=(ANCHO / 2 + 0.285, -0.0, 0.75), rotation=(0, math.radians(90), 0))
    punto = bpy.context.object
    punto.name = "PuntoCorona"
    E.asignar(punto, M["anillo"])
    boton = E.caja_redondeada("Boton", (0.14, 0.42, 1.3), 0.06, segmentos=6)
    boton.location = (ANCHO / 2 + 0.03, 0, -0.75)
    E.asignar(boton, M["titanio"])
    partes = [caja, vidrio, pantalla, anillo, arco, hora, dato, corona, punto, boton]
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


def correa_lisa(nombre, mat, grosor=0.32):
    t = tira(nombre, LARGO, ANCHO_CORREA, grosor)
    E.activar(t)
    bv = t.modifiers.new("Bisel", "BEVEL")
    bv.width = min(0.13, grosor * 0.45)
    bv.segments = 6
    bpy.ops.object.modifier_apply(modifier=bv.name)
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


def montar_correa(partes_fn, nombre):
    """Dos mitades (arriba y abajo) unidas a un vacío que se desliza en X."""
    grupo = E.vacio(nombre)
    for lado, z0 in (("A", ALTO / 2 - 0.35), ("B", -ALTO / 2 + 0.35)):
        o = partes_fn(f"{nombre}-{lado}")
        if lado == "B":
            o.rotation_euler = (math.radians(180), 0, 0)
            bpy.ops.object.select_all(action="DESELECT")
        o.location = (0, 0.05, z0)
        curvar(o, math.radians(-75 if lado == "A" else 75), LARGO)
        o.parent = grupo
    return grupo


def construir():
    E.limpiar()
    E.motor(muestras=128)
    E.mundo("studio_small_09", fuerza=0.7, giro=math.radians(-30))
    M = {
        "titanio": E.principled("Titanio", (0.62, 0.6, 0.57), 0.24, 1.0, **{"Anisotropic": 0.3}),
        "cristal": mat_cristal(),
        "negro": E.principled("PantallaNegra", (0.002, 0.002, 0.003), 0.15),
        "anillo": E.principled("Anillo", (1.0, 0.3, 0.06), 0.4, 0.0, **{"Emission Color": (1.0, 0.3, 0.06, 1), "Emission Strength": 2.2}),
        "anillo_fondo": E.principled("AnilloFondo", (0.1, 0.03, 0.01), 0.5, 0.0, **{"Emission Color": (0.35, 0.08, 0.02, 1), "Emission Strength": 0.4}),
        "texto": E.principled("Texto", (1, 1, 1), 0.4, 0.0, **{"Emission Color": (1, 0.97, 0.93, 1), "Emission Strength": 1.6}),
        "texto_tenue": E.principled("TextoTenue", (0.6, 0.6, 0.6), 0.4, 0.0, **{"Emission Color": (0.55, 0.55, 0.55, 1), "Emission Strength": 1.0}),
        "silicona": E.principled("Deportiva", (0.035, 0.036, 0.04), 0.48, 0.0, **{"Sheen Weight": 0.15, "Coat Weight": 0.1}),
        "tejido": mat_tejido(),
        "acero": E.principled("Acero", (0.78, 0.77, 0.75), 0.16, 1.0),
        "milanesa": mat_milanesa(),
    }
    raiz = E.vacio("Reloj")
    for p in caja_reloj(M):
        p.parent = raiz
    correas = {
        "Deportiva": montar_correa(lambda n: correa_lisa(n, M["silicona"]), "Deportiva"),
        "Tejida": montar_correa(lambda n: correa_lisa(n, M["tejido"]), "Tejida"),
        "Eslabones": montar_correa(lambda n: correa_lisa(n, M["milanesa"], grosor=0.2), "Eslabones"),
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
