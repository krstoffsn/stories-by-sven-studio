# Shared Blender helpers for "models as code": every character, prop and environment is a Python script that builds
# its model headless and writes a GLB the Three.js engine loads (see WORKFLOW_BLENDER.md).
#
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/jasper.py
#
# Coordinates: author everything in ENGINE space (studs; x right, y up, +z = the character's front / toward the
# default camera). Model.finish() rotates into Blender's Z-up frame and the glTF exporter rotates it back, so the
# numbers in a script are the numbers the engine sees.
import math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # engine (x, y, z) -> Blender (x, -z, y)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


# ---------- colour ----------
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(hex_, min_l=0.0):
    """sRGB hex -> linear RGB (Blender's colour space). min_l lifts dark colours like the engine's lightDef (no blacks)."""
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    if min_l:
        import colorsys
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        if ll < min_l:
            r, g, b = colorsys.hls_to_rgb(hh, min_l, max(ss, 0.12))
    return (_lin(r), _lin(g), _lin(b), 1.0)


MATS = {}


def mat(name, hex_, rough=0.85, metal=0.0, emit=None, emit_strength=1.0, min_l=0.0):
    """one Principled BSDF material per name (the glTF exporter maps it 1:1 to MeshStandardMaterial)"""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = rgb(hex_, min_l)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = rgb(emit)
        p.inputs["Emission Strength"].default_value = emit_strength
    MATS[name] = m
    return m


# ---------- geometry ----------
def _rot(r):
    """(rx, ry, rz) degrees in engine space, applied X then Y then Z"""
    rx, ry, rz = (math.radians(a) for a in (r or (0, 0, 0)))
    return Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")


class Model:
    """one mesh object (many materials) hanging under an optional named node; geometry in the node's local space"""

    def __init__(self, name, parent=None, at=(0, 0, 0)):
        self.name, self.bm, self.mats = name, bmesh.new(), []
        self.parent, self.at = parent, Vector(at)
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _add(self, tmp, m, M, smooth):
        mi = self._mi(m)
        bmesh.ops.transform(tmp, matrix=M, verts=tmp.verts)
        for f in tmp.faces:
            f.material_index = mi
            f.smooth = smooth
        me = bpy.data.meshes.new("_tmp")
        tmp.to_mesh(me)
        tmp.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    def box(self, size, pos, m, bevel=0.06, rot=None, segs=2):
        """box of size (sx, sy, sz) centred at pos; bevel in studs (0 = hard edges)"""
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        bmesh.ops.scale(t, vec=Vector(size), verts=t.verts)
        if bevel > 0:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=min(bevel, min(size) * 0.45), segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        self._add(t, m, Matrix.Translation(pos) @ _rot(rot), smooth=bevel > 0)
        return self

    def cyl(self, r, h, pos, m, segs=16, r2=None, rot=None, smooth=True):
        """cylinder (or cone with r2) along engine +y, centred at pos"""
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
        # create_cone builds along Blender-local z; turn it to engine +y before placing
        self._add(t, m, Matrix.Translation(pos) @ _rot(rot) @ Matrix.Rotation(-math.pi / 2, 4, "X"), smooth=smooth)
        return self

    def ball(self, r, pos, m, scale=(1, 1, 1), subdiv=2):
        t = bmesh.new()
        bmesh.ops.create_icosphere(t, subdivisions=subdiv, radius=r)
        bmesh.ops.scale(t, vec=Vector(scale), verts=t.verts)
        self._add(t, m, Matrix.Translation(pos), smooth=True)
        return self

    def dome(self, r, pos, m, scale=(1, 1, 1), cut=(0.0, 0.0), segs=28, rings=14):
        """sphere shell kept above the plane y > cut[0] + cut[1] * z (unit-sphere units): cut=(0.1, 0.6) is high at the
        front (open for the face) and low at the back. Used for hair caps."""
        t = bmesh.new()
        bmesh.ops.create_uvsphere(t, u_segments=segs, v_segments=rings, radius=1.0)
        # create_uvsphere poles lie on local z; turn to engine y first
        bmesh.ops.rotate(t, verts=t.verts, matrix=Matrix.Rotation(-math.pi / 2, 3, "X"))
        bmesh.ops.delete(t, geom=[v for v in t.verts if v.co.y < cut[0] + cut[1] * v.co.z], context="VERTS")
        bmesh.ops.scale(t, vec=Vector(scale) * r, verts=t.verts)
        self._add(t, m, Matrix.Translation(pos), smooth=True)
        return self

    def prism(self, w, h, d, pos, m, rot=None):
        """gable roof wedge: width w along x, ridge height h, depth d along z; base centred at pos"""
        t = bmesh.new()
        v = [t.verts.new(p) for p in [(-w / 2, 0, -d / 2), (w / 2, 0, -d / 2), (0, h, -d / 2), (-w / 2, 0, d / 2), (w / 2, 0, d / 2), (0, h, d / 2)]]
        for f in [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]:
            t.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        self._add(t, m, Matrix.Translation(pos) @ _rot(rot), smooth=False)
        return self

    def lathe(self, profile, segs, m, pos=(0, 0, 0), uv_height=None):
        """surface of revolution around +y with the same vertex order and UVs as THREE.LatheGeometry(phiStart=-PI):
        u = i/segs (0.5 = front, +z), v = y/uv_height. Used for the head so the engine's face textures fit."""
        t = bmesh.new()
        uvl = t.loops.layers.uv.new("UVMap")
        H = uv_height or max(y for _, y in profile)
        rows = []
        for i in range(segs + 1):
            phi = -math.pi + 2 * math.pi * i / segs
            rows.append([t.verts.new((r * math.sin(phi), y, r * math.cos(phi))) for r, y in profile])
        for i in range(segs):
            for j in range(len(profile) - 1):
                q = [rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]]
                if len({v.co.to_tuple(5) for v in q}) < 3:
                    continue
                try:
                    f = t.faces.new(q)
                except ValueError:
                    continue
                for lp, (ii, jj) in zip(f.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                    # glTF stores v top-down; the engine's CanvasTexture is flipY, so store 1 - y/H here
                    lp[uvl].uv = (ii / segs, 1 - profile[jj][1] / H)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        self._add(t, m, Matrix.Translation(pos), smooth=True)
        return self

    def text(self, s, size, pos, m, depth=0.08, rot=None, align="CENTER"):
        """3D lettering (Blender font -> mesh), facing +z"""
        cu = bpy.data.curves.new("_txt", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, depth / 2, align, "CENTER"
        ob = bpy.data.objects.new("_txt", cu)
        bpy.context.scene.collection.objects.link(ob)
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
        t = bmesh.new()
        t.from_mesh(me)
        bpy.data.meshes.remove(me)
        # font is built in Blender's XY plane (z up out of the text) = engine x/y plane facing +z after the frame swap;
        # we author in engine space, so turn Blender-local (x, y, z) into engine (x, y, z) as-is: text lies in x/y, extrudes along z
        self._add(t, m, Matrix.Translation(pos) @ _rot(rot), smooth=False)
        return self

    def finish(self):
        """turn the accumulated geometry into a Blender object under its node"""
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.transform(self.bm, matrix=TO_BLENDER, verts=self.bm.verts)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        if any(p.use_smooth for p in me.polygons):
            me.set_sharp_from_angle(angle=math.radians(38))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        if self.parent is not None:
            ob.parent = self.parent
        return ob


def node(name, at=(0, 0, 0), parent=None):
    """a named empty = a glTF node the engine looks up by name (a joint pivot for characters)"""
    e = bpy.data.objects.new(name, None)
    e.location = TO_BLENDER @ Vector(at)
    if parent is not None:
        e.parent = parent
    bpy.context.scene.collection.objects.link(e)
    return e


def export(rel_path):
    """write the scene to ROOT/rel_path as GLB (Y-up, materials, no animation)"""
    out = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True, export_animations=False, export_cameras=False, export_lights=False)
    tris = sum(len(o.data.loop_triangles) for o in bpy.data.objects if o.type == "MESH" and (o.data.calc_loop_triangles() or True))
    print(f"[blocky] wrote {rel_path}: {sum(1 for o in bpy.data.objects if o.type == 'MESH')} meshes, {len(bpy.data.materials)} materials, {tris} triangles, {os.path.getsize(out) // 1024} KB")
    return out
