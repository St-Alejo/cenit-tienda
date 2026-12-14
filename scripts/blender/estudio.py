"""Estudio común para las secuencias de Cénit (Blender 5.2 + Cycles).

Unidad de trabajo: 1 unidad = 1 cm. Los productos se modelan por código con biselados reales.
El fondo se renderiza transparente y se compone después sobre el color exacto de cada sección
(scripts/frames.py), así el lienzo se funde con la página.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HDRI = os.path.join(RAIZ, "assets", "hdri")


def limpiar():
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coleccion in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves, bpy.data.actions):
        for d in list(coleccion):
            if d.users == 0:
                coleccion.remove(d)


def motor(muestras=96, ancho=1600, alto=900):
    s = bpy.context.scene
    try:
        s.render.engine = "CYCLES"
    except TypeError:
        pass
    c = s.cycles
    c.samples = muestras
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    c.max_bounces = 10
    c.glossy_bounces = 6
    c.transmission_bounces = 10
    c.caustics_reflective = False
    c.caustics_refractive = False
    # GPU (OptiX en la RTX 4070; CUDA si no hay OptiX).
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = tipo
            prefs.get_devices()
            usados = 0
            for d in prefs.devices:
                d.use = d.type == tipo
                usados += d.use
            if usados:
                c.device = "GPU"
                break
        except TypeError:
            continue
    r = s.render
    r.resolution_x, r.resolution_y = ancho, alto
    r.resolution_percentage = 100
    r.film_transparent = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "8"
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    s.unit_settings.system = "METRIC"


def mundo(nombre="studio_small_09", fuerza=0.9, giro=0.0):
    w = bpy.data.worlds.get("Estudio") or bpy.data.worlds.new("Estudio")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapa = nt.nodes.new("ShaderNodeMapping")
    mapa.inputs["Rotation"].default_value[2] = giro
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(HDRI, f"{nombre}.hdr"), check_existing=True)
    fondo = nt.nodes.new("ShaderNodeBackground")
    fondo.inputs["Strength"].default_value = fuerza
    salida = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(coord.outputs["Generated"], mapa.inputs["Vector"])
    nt.links.new(mapa.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], fondo.inputs["Color"])
    nt.links.new(fondo.outputs["Background"], salida.inputs["Surface"])


def luz_area(nombre, pos, mirar=(0, 0, 0), energia=200.0, tam=(30, 30), color=(1, 1, 1), forma="RECTANGLE"):
    d = bpy.data.lights.new(nombre, "AREA")
    d.energy = energia
    d.shape = forma
    d.size, d.size_y = tam
    d.color = color
    o = bpy.data.objects.new(nombre, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    apuntar(o, mirar)
    return o


def apuntar(o, objetivo):
    dir_ = Vector(objetivo) - Vector(o.location)
    o.rotation_euler = dir_.to_track_quat("-Z", "Y").to_euler()


def camara(pos, objetivo=(0, 0, 0), focal=85, sensor=36):
    d = bpy.data.cameras.new("Camara")
    d.lens = focal
    d.sensor_width = sensor
    d.clip_start = 0.5
    d.clip_end = 2000
    o = bpy.data.objects.new("Camara", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    apuntar(o, objetivo)
    bpy.context.scene.camera = o
    return o


# --- Materiales -------------------------------------------------------------------------------

def principled(nombre, color, rugosidad=0.3, metal=0.0, **extra):
    m = bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rugosidad
    p.inputs["Metallic"].default_value = metal
    for k, v in extra.items():
        sock = p.inputs.get(k)
        if sock is not None:
            sock.default_value = v
    return m


def asignar(o, *mats):
    o.data.materials.clear()
    for m in mats:
        o.data.materials.append(m)


# --- Geometría --------------------------------------------------------------------------------

def caja_redondeada(nombre, dims, radio, segmentos=10, aplicar=True):
    """Caja con todas las aristas redondeadas (bisel real aplicado), centrada en el origen."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = nombre
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("Bisel", "BEVEL")
    b.width = radio
    b.segments = segmentos
    b.limit_method = "NONE"
    b.profile = 0.5
    b.harden_normals = False
    if aplicar:
        bpy.ops.object.modifier_apply(modifier=b.name)
    suave(o)
    return o


def suave(o, angulo=60):
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        o.data.set_sharp_from_angle(angle=math.radians(angulo))
    except Exception:
        pass


def cortar(o, z, quedar="abajo", rellenar=True):
    """Corta la malla por el plano z (local) y rellena la tapa."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(
        bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1),
        clear_outer=(quedar == "abajo"), clear_inner=(quedar == "arriba"),
    )
    if rellenar:
        bordes = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if bordes:
            bmesh.ops.holes_fill(bm, edges=bordes, sides=0)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def activar(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def booleano(o, cortador, op="DIFFERENCE", aplicar=True, borrar=True):
    activar(o)
    m = o.modifiers.new("Bool", "BOOLEAN")
    m.operation = op
    m.object = cortador
    m.solver = "EXACT"
    if aplicar:
        bpy.ops.object.modifier_apply(modifier=m.name)
        if borrar:
            bpy.data.objects.remove(cortador, do_unlink=True)


def vacio(nombre, pos=(0, 0, 0)):
    o = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    return o


def clave(o, frame, **props):
    for k, v in props.items():
        setattr(o, k, v)
        o.keyframe_insert(data_path=k, frame=frame)


def suavizar_claves(objs, interp="BEZIER", easing="EASE_IN_OUT"):
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        curvas = []
        try:
            curvas = list(ad.action.fcurves)
        except AttributeError:
            # Acciones por capas (Blender 4.4+)
            for capa in ad.action.layers:
                for tira in capa.strips:
                    for bolsa in tira.channelbags:
                        curvas += list(bolsa.fcurves)
        for fc in curvas:
            for k in fc.keyframe_points:
                k.interpolation = interp
                k.easing = easing
                k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
