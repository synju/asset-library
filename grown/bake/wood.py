"""For Blender: fewer triangles for the wood of a plant. blender -b --factory-startup -P wood.py -- in.npz out.npz"""
import sys

import bmesh
import bpy
import numpy as np

source, target = sys.argv[-2:]
read = np.load(source)
NEAR = 0.015        # m
out = {}
for key, far in [(k, far) for k in {k.rsplit("/", 1)[0] for k in read.files} for far in ("", " far")]:
    at, uv, tri, many = (read[f"{key}/{k}"] for k in ("at", "uv", "tri", "many"))
    if far:
        tri, many = read[f"{key}/large"], max(int(many) // 25, 60)
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata(at.tolist(), [], tri.tolist())
    layer = mesh.uv_layers.new()
    layer.data.foreach_set("uv", uv[tri.ravel()].ravel())
    thing = bpy.data.objects.new(key, mesh)
    bpy.context.collection.objects.link(thing)
    close = 1e-5
    while True:
        b = bmesh.new()
        b.from_mesh(mesh)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=close)
        b.to_mesh(mesh)
        b.free()
        if len(mesh.polygons) <= many or close == NEAR:
            break
        less = thing.modifiers.new("less", "DECIMATE")
        less.ratio = float(many) / len(mesh.polygons)
        fewer = bpy.data.meshes.new_from_object(thing.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        if len(fewer.polygons) < 1.3 * many + 50:
            mesh = fewer
            break
        # Tangled wood does not get simpler so, it gets flat pieces. Points that are close together become one:
        # for a near look only that, and for afar until it does get simpler.
        thing.modifiers.clear()
        close = max(close * 1.5, 0.004) if far else NEAR
    mesh.shade_smooth()
    mesh.calc_loop_triangles()
    loops = np.empty(len(mesh.loop_triangles) * 3, "i4")
    mesh.loop_triangles.foreach_get("loops", loops)
    corner = np.empty(len(mesh.loops), "i4")
    mesh.loops.foreach_get("vertex_index", corner)
    places = np.empty(len(mesh.vertices) * 3, "f4")
    mesh.vertices.foreach_get("co", places)
    faces = np.empty(len(mesh.vertices) * 3, "f4")
    mesh.vertices.foreach_get("normal", faces)
    flat = np.empty(len(mesh.loops) * 2, "f4")
    mesh.uv_layers[0].data.foreach_get("uv", flat)
    v = corner[loops]
    out[f"{key}{far}/at"], out[f"{key}{far}/out"], out[f"{key}{far}/uv"] = places.reshape(-1, 3)[v], faces.reshape(-1, 3)[v], flat.reshape(-1, 2)[loops]
np.savez(target, **out)
