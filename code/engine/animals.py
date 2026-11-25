# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Library animals, in the show's family: cel-shaded rounded bodies, the plum ink outline, small dark oval eyes, simple
posable parts. Data in library/animals/<id>.json (kind, name, colours); built by kind.

    a = animals.Animal.from_library("small_dog")
    a.pose(loc=(x, y, 0), yaw=0.0, walk=phase_or_None, t=frame)
"""
import json
import math
import os

from mathutils import Matrix, Vector

import char
import geo
import mats

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "library", "animals")
INK = 0.006


def _m(name, color, shade=0.74, gloss=0.08):
    return char.toon_flat(name, color, shade_mult=shade, gloss=gloss)


def _part(parts, name, ob, ink=INK):
    geo.add_outline(ob, ink, mats.outline_mat())
    parts[name] = ob
    return ob


def _eye(name, r, coll):
    return geo.sphere(name, r, mat=char.toon_flat("AnimalEye", "#2a0c22", shade_mult=0.9, gloss=0.8), coll=coll, segs=12, rings=8)


class Animal:
    """parts: name -> object built at the origin; rest: name -> local matrix (relative to the body root)."""

    def __init__(self, lib_id, spec, coll=None):
        self.id, self.spec = lib_id, spec
        self.coll = coll or geo.collection("Cast")
        self.parts, self.rest = {}, {}
        getattr(self, "_build_" + spec["kind"])(spec)
        for ob in self.parts.values():
            ob.matrix_world = Matrix.Translation((0, 0, -100))

    @classmethod
    def from_library(cls, lib_id, coll=None):
        with open(os.path.join(LIB, lib_id + ".json"), encoding="utf-8") as fh:
            return cls(lib_id, json.load(fh), coll)

    def all_objects(self):
        return list(self.parts.values())

    # ---------------------------------------------------------------- builders (forward is -Y, origin at the feet)
    def _add(self, name, ob, M, ink=INK, outline=True):
        if outline:
            geo.add_outline(ob, ink, mats.outline_mat())
        self.parts[name] = ob
        self.rest[name] = M

    def _sph(self, name, r, color, M, scale=(1, 1, 1), ink=INK, gloss=0.08):
        ob = geo.sphere(f"{self.id}_{name}", r, mat=_m(f"{self.id}_{name}m", color, gloss=gloss), coll=self.coll, segs=24, rings=14)
        self._add(name, ob, M @ Matrix.Diagonal((*scale, 1.0)), ink)

    def _cyl(self, name, r, h, color, M, r2=None, ink=INK):
        ob = geo.cyl(f"{self.id}_{name}", r, h, mat=_m(f"{self.id}_{name}m", color), r2=r2, coll=self.coll, segs=14)
        self._add(name, ob, M, ink)

    def _eyes(self, x, y, z, r, brows=True):
        bm = char.toon_flat("AnimalBrow", "#2a0c22", shade_mult=0.9, gloss=0.1)
        for sx in (-1, 1):
            e = _eye(f"{self.id}_eye{sx}", r, self.coll)
            self._add(f"eye{sx}", e, Matrix.Translation((sx * x, y, z)) @ Matrix.Diagonal((0.8, 0.5, 1.2, 1.0)), outline=False)
            if brows:                                   # a little brow, like the cast's: animals act too
                b = geo.sphere(f"{self.id}_brow{sx}", r, mat=bm, coll=self.coll, segs=12, rings=6)
                self._add(f"brow{sx}", b, Matrix.Translation((sx * x * 1.05, y + r * 0.2, z + r * 2.0)) @
                          Matrix.Rotation(sx * 0.12, 4, "Y") @ Matrix.Diagonal((1.5, 0.45, 0.42, 1.0)), outline=False)

    def _paws(self, legs, r, color):
        for name, (x, y) in legs.items():
            self._sph(name + "p", r, color, Matrix.Translation((x, y - r * 0.3, r * 0.75)), (1.0, 1.25, 0.75), ink=INK)

    def _build_gator(self, s):
        self.neck = (0, -0.42, 0.2)
        c, b = s.get("color", "#5f8a4a"), s.get("belly", "#d9d0a0")
        T = Matrix.Translation
        self._sph("body", 0.3, c, T((0, 0.1, 0.18)), (0.75, 1.9, 0.42))
        self._sph("belly", 0.28, b, T((0, 0.1, 0.12)), (0.72, 1.8, 0.3))
        self._sph("head", 0.2, c, T((0, -0.55, 0.2)), (0.8, 1.2, 0.5))
        self._sph("snout", 0.17, c, T((0, -0.92, 0.16)), (0.55, 1.75, 0.3))
        for k in range(7):                                          # a row of little white teeth along each jaw
            for sx in (-1, 1):
                self._cyl(f"tooth{k}{sx}", 0.013, 0.035, "#fbf8f1",
                          T((sx * (0.085 - 0.006 * k), -0.72 - 0.06 * k, 0.14)) @ Matrix.Rotation(math.pi, 4, "X"), r2=0.0, ink=0.003)
        self._sph("tail", 0.22, c, T((0, 0.85, 0.13)), (0.5, 2.2, 0.32))
        for k, (x, y) in enumerate(((-0.2, -0.25), (0.2, -0.25), (-0.2, 0.42), (0.2, 0.42))):
            self._sph(f"leg{k}", 0.08, c, T((x, y, 0.06)), (1.2, 1.0, 0.8))
        for k in range(6):                                          # back ridges
            self._cyl(f"ridge{k}", 0.04, 0.09, "#46703a", T((0, -0.25 + k * 0.17, 0.27)), r2=0.0)
        self._eyes(0.1, -0.6, 0.32, 0.035, brows=False)
        for sx in (-1, 1):
            self._sph(f"brow{sx}", 0.05, c, T((sx * 0.1, -0.58, 0.3)), (1.0, 1.0, 0.7))
        self.head_parts = ("head", "snout", "eye-1", "eye1", "brow-1", "brow1") + tuple(f"tooth{k}{sx}" for k in range(7) for sx in (-1, 1))

    def _build_flamingo(self, s):
        self.neck = (0, -0.15, 1.2)
        c = s.get("color", "#ff8fa3")
        T = Matrix.Translation
        self._sph("body", 0.16, c, T((0, 0.0, 0.72)), (0.8, 1.3, 0.8))
        self._sph("wing", 0.14, "#ff6f91", T((0, 0.05, 0.75)), (0.85, 1.2, 0.6))
        neck = geo.tube(f"{self.id}_neck", [(0, -0.12, 0.8), (0, -0.2, 0.98), (0, -0.12, 1.12), (0, -0.16, 1.24)], 0.03,
                        _m(f"{self.id}_neckm", c), self.coll)
        self._add("neck", neck, Matrix.Identity(4))
        self._sph("head", 0.065, c, T((0, -0.18, 1.27)))
        self._cyl("beak", 0.026, 0.07, "#f6e6e0", T((0, -0.235, 1.265)) @ Matrix.Rotation(1.9, 4, "X"), r2=0.02)
        self._cyl("beaktip", 0.02, 0.07, "#2a2530", T((0, -0.3, 1.24)) @ Matrix.Rotation(2.6, 4, "X"), r2=0.006)
        for sx in (-1, 1):
            leg = geo.tube(f"{self.id}_leg{sx}", [(sx * 0.03, 0.0, 0.62), (sx * 0.03, 0.02, 0.32), (sx * 0.03, 0.0, 0.02)], 0.012,
                           _m(f"{self.id}_legm", "#ff9bb0"), self.coll)
            self._add("legL" if sx < 0 else "legR", leg, Matrix.Identity(4))
        self._eyes(0.046, -0.226, 1.296, 0.014)
        self.head_parts = ("head", "beak", "beaktip", "eye-1", "eye1", "brow-1", "brow1")

    def _build_pelican(self, s):
        self.neck = (0, -0.15, 0.6)
        T = Matrix.Translation
        c, w = s.get("color", "#8d857a"), s.get("wing", "#6d665c")
        self._sph("body", 0.22, c, T((0, 0.02, 0.34)), (0.8, 1.25, 0.85))
        self._sph("wing", 0.2, w, T((0, 0.08, 0.36)), (0.85, 1.15, 0.65))
        for k, (y, z) in enumerate(((-0.12, 0.5), (-0.16, 0.6), (-0.18, 0.7))):
            self._sph(f"neck{k}", 0.065, "#f3efe6", T((0, y, z)), ink=0.005)
        self._sph("head", 0.09, "#f3efe6", T((0, -0.2, 0.8)))
        self._sph("cap", 0.06, "#ffd05a", T((0, -0.19, 0.875)), (1.0, 1.0, 0.45), ink=0.0)
        self._sph("bill", 0.22, "#f2a93b", T((0, -0.42, 0.785)), (0.17, 1.0, 0.11), ink=0.012)
        self._sph("pouch", 0.1, "#e8b070", T((0, -0.4, 0.71)), (0.55, 1.7, 0.75), ink=0.008)
        for sx in (-1, 1):
            self._cyl("legL" if sx < 0 else "legR", 0.016, 0.16, "#f2a93b", T((sx * 0.06, 0.0, 0.0)))
        self._eyes(0.062, -0.265, 0.835, 0.016)
        self.head_parts = ("head", "cap", "bill", "pouch", "eye-1", "eye1", "brow-1", "brow1")

    def _build_gull(self, s):
        self.neck = (0, -0.13, 0.28)
        T = Matrix.Translation
        self._sph("body", 0.12, "#fbf8f1", T((0, 0, 0.2)), (0.8, 1.5, 0.8))
        self._sph("wing", 0.11, s.get("wing", "#a8b0b8"), T((0, 0.05, 0.22)), (0.9, 1.4, 0.55))
        self._sph("wingtip", 0.06, "#2a2530", T((0, 0.17, 0.235)), (0.8, 1.2, 0.45))
        self._sph("head", 0.07, "#fbf8f1", T((0, -0.16, 0.3)))
        self._cyl("beak", 0.018, 0.08, "#ffd05a", T((0, -0.21, 0.3)) @ Matrix.Rotation(math.pi / 2, 4, "X"), r2=0.006)
        for sx in (-1, 1):
            self._cyl("legL" if sx < 0 else "legR", 0.008, 0.1, "#ff9b6a", T((sx * 0.03, 0.0, 0.0)))
        self._eyes(0.05, -0.21, 0.322, 0.012)
        self.head_parts = ("head", "beak", "eye-1", "eye1", "brow-1", "brow1")

    def _build_small_dog(self, s):
        self.neck = (0, -0.1, 0.28)
        c, a = s.get("color", "#f3e2c8"), s.get("accent", "#c98d5a")
        T = Matrix.Translation
        self._sph("body", 0.13, c, T((0, 0.04, 0.17)), (0.85, 1.35, 0.85))
        self._sph("head", 0.11, c, T((0, -0.16, 0.3)))
        self._sph("snout", 0.05, c, T((0, -0.26, 0.27)), (1.0, 1.1, 0.8))
        self._sph("nose", 0.02, "#2a2530", T((0, -0.31, 0.29)))
        for sx in (-1, 1):
            self._sph(f"ear{sx}", 0.05, a, T((sx * 0.08, -0.14, 0.4)) @ Matrix.Rotation(sx * 0.5, 4, "Y"), (0.6, 0.35, 1.2), ink=0.014)
        for k, (x, y) in enumerate(((-0.06, -0.06), (0.06, -0.06), (-0.06, 0.13), (0.06, 0.13))):
            self._cyl(f"leg{k}", 0.025, 0.1, c, T((x, y, 0.0)))
        self._sph("tail", 0.03, a, T((0, 0.2, 0.26)), (0.7, 0.7, 1.6))
        self._cyl("collar", 0.07, 0.02, s.get("collar", "#ff6f91"), T((0, -0.12, 0.22)) @ Matrix.Rotation(0.4, 4, "X"))
        self._paws({"leg0": (-0.06, -0.06), "leg1": (0.06, -0.06), "leg2": (-0.06, 0.13), "leg3": (0.06, 0.13)}, 0.03, c)
        self._eyes(0.05, -0.255, 0.335, 0.016)
        self.head_parts = ("head", "snout", "nose", "ear-1", "ear1", "eye-1", "eye1", "brow-1", "brow1")

    def _build_stray_cat(self, s):
        self.neck = (0, -0.12, 0.28)
        c, a = s.get("color", "#8a8f98"), s.get("accent", "#5a5f68")
        T = Matrix.Translation
        self._sph("body", 0.13, c, T((0, 0.04, 0.17)), (0.75, 1.5, 0.8))
        self._sph("stripe", 0.13, a, T((0, 0.04, 0.2)), (0.5, 1.4, 0.7))
        self._sph("head", 0.1, c, T((0, -0.17, 0.3)), (1.05, 1.0, 0.95))
        for sx in (-1, 1):
            self._cyl(f"ear{sx}", 0.04, 0.07, c, T((sx * 0.06, -0.15, 0.37)), r2=0.0)
        for k, (x, y) in enumerate(((-0.05, -0.05), (0.05, -0.05), (-0.05, 0.14), (0.05, 0.14))):
            self._cyl(f"leg{k}", 0.022, 0.1, c, T((x, y, 0.0)))
        for k, y in enumerate((-0.02, 0.06, 0.14)):
            self._sph(f"band{k}", 0.12, a, T((0, y, 0.215)), (0.82, 0.22, 0.62), ink=0.0)
        for k, (y, z) in enumerate(((0.21, 0.2), (0.25, 0.23), (0.28, 0.27), (0.3, 0.31), (0.315, 0.355), (0.315, 0.4), (0.305, 0.44))):
            self._sph(f"tail{k}", 0.029 - 0.002 * k, a, T((0, y, z)), (1.0, 1.0, 1.25), ink=0.004)
        self._sph("nose", 0.015, "#ff8fa3", T((0, -0.27, 0.29)))
        self._paws({"leg0": (-0.05, -0.05), "leg1": (0.05, -0.05), "leg2": (-0.05, 0.14), "leg3": (0.05, 0.14)}, 0.027, c)
        self._eyes(0.046, -0.26, 0.325, 0.016)
        self.head_parts = ("head", "ear-1", "ear1", "nose", "eye-1", "eye1", "brow-1", "brow1")

    # ---------------------------------------------------------------- pose
    def pose(self, loc=(0, 0, 0), yaw=0.0, walk=None, t=0.0, head_turn=0.0):
        bob = 0.0 if walk is None else 0.015 * abs(math.sin(walk * 2 * math.pi))
        breath = 0.006 * math.sin(t * 0.2)
        root = Matrix.Translation(Vector(loc) + Vector((0, 0, bob))) @ Matrix.Rotation(yaw, 4, "Z")
        hp = getattr(self, "head_parts", ())
        P = Matrix.Translation(getattr(self, "neck", (0, 0, 0)))
        nod = P @ Matrix.Rotation(0.06 * math.sin(t * 0.17), 4, "X") @ Matrix.Rotation(head_turn, 4, "Z") @ P.inverted()
        for name, ob in self.parts.items():
            M = self.rest[name]
            if name in hp:
                M = nod @ M
            if name.startswith("leg") and walk is not None:
                ph = walk * 2 * math.pi + (0 if name.rstrip("p") in ("leg0", "leg3", "legL") else math.pi)
                M = Matrix.Translation((0, 0.03 * math.sin(ph), 0.012 * max(0.0, math.sin(ph)))) @ M
            if name.startswith("tail"):
                M = Matrix.Rotation(0.25 * math.sin(t * 0.5), 4, "Z") @ M
            if name == "body":
                M = Matrix.Translation((0, 0, breath)) @ M
            ob.matrix_world = root @ M
        return self
