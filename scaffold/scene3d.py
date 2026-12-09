"""3D scene plumbing: rays, spheres, a Cornell box, a camera, and a
multi-core renderer. You should not need to change anything here.

The Cornell box follows smallpt (Kevin Beason): the walls are huge spheres,
and the light is a sphere poking through the ceiling.
"""
import math
import multiprocessing as mp
import os
import random
import sys
import time

from .vec import Vec, BLACK

EPS = 1e-4


class Ray:
    __slots__ = ("o", "d")

    def __init__(self, origin, direction):
        self.o = origin
        self.d = direction  # unit length


class Material:
    def __init__(self, albedo=BLACK, emission=BLACK, kind="diffuse"):
        self.albedo = albedo      # fraction of light reflected, per RGB channel
        self.emission = emission  # light emitted (radiance), per RGB channel
        self.kind = kind          # "diffuse" or "mirror"


class Hit:
    __slots__ = ("t", "point", "normal", "material")

    def __init__(self, t, point, normal, material):
        self.t = t
        self.point = point
        self.normal = normal      # unit length, facing the incoming ray
        self.material = material


class Sphere:
    def __init__(self, radius, center, material):
        self.r = radius
        self.c = center
        self.material = material

    def intersect(self, ray):
        """Distance t along the ray to the nearest hit in front of it, or None."""
        op = self.c - ray.o
        b = op.dot(ray.d)
        det = b * b - op.dot(op) + self.r * self.r
        if det < 0:
            return None
        det = math.sqrt(det)
        t = b - det
        if t > EPS:
            return t
        t = b + det
        if t > EPS:
            return t
        return None


class Scene:
    def __init__(self, objects):
        self.objects = objects

    def intersect(self, ray):
        """The closest Hit along the ray, or None if the ray escapes."""
        best_t, best = math.inf, None
        for obj in self.objects:
            t = obj.intersect(ray)
            if t is not None and t < best_t:
                best_t, best = t, obj
        if best is None:
            return None
        p = ray.o + ray.d * best_t
        n = (p - best.c).norm()
        if n.dot(ray.d) > 0:      # make the normal face the ray
            n = -n
        return Hit(best_t, p, n, best.material)


def cornell_box(mirror_sphere=True):
    white = Material(albedo=Vec(.75, .75, .75))
    red = Material(albedo=Vec(.75, .25, .25))
    blue = Material(albedo=Vec(.25, .25, .75))
    black = Material()
    light = Material(emission=Vec(5, 5, 5))
    big = 1e5
    objs = [
        Sphere(big, Vec(big + 1, 40.8, 81.6), red),          # left
        Sphere(big, Vec(-big + 99, 40.8, 81.6), blue),       # right
        Sphere(big, Vec(50, 40.8, big), white),              # back
        Sphere(big, Vec(50, 40.8, -big + 170), black),       # front (behind camera)
        Sphere(big, Vec(50, big, 81.6), white),              # floor
        Sphere(big, Vec(50, -big + 81.6, 81.6), white),      # ceiling
        Sphere(16.5, Vec(73, 16.5, 78), white),              # diffuse ball
        Sphere(600, Vec(50, 681.6 - .75, 81.6), light),      # ceiling light (a disc ~30 wide)
    ]
    objs.append(Sphere(16.5, Vec(27, 16.5, 47),
                       Material(albedo=Vec(.999, .999, .999), kind="mirror")
                       if mirror_sphere else white))
    return Scene(objs)


class Camera:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.pos = Vec(50, 52, 295.6)
        self.dir = Vec(0, -0.042612, -1).norm()
        fov = .5135
        self.cx = Vec(width * fov / height, 0, 0)
        self.cy = self.cx.cross(self.dir).norm() * fov

    def ray(self, px, py, rng):
        """A ray through pixel (px, py), jittered inside the pixel.
        py = 0 is the top row."""
        sx = (px + rng.random()) / self.w - .5
        sy = .5 - (py + rng.random()) / self.h
        d = (self.cx * sx + self.cy * sy + self.dir).norm()
        return Ray(self.pos + d * 140, d)   # start inside the box


# ---------------------------------------------------------------------------
# Rendering

_JOB = None


def _render_row(y):
    radiance, scene, cam, spp, seed = _JOB
    rng = random.Random(seed * 100003 + y)
    row = []
    for x in range(cam.w):
        acc = Vec()
        for _ in range(spp):
            acc = acc + radiance(scene, cam.ray(x, y, rng), 0, rng)
        row.append(acc / spp)
    return row


def _tonemap(c):
    return tuple(min(1.0, max(0.0, v)) ** (1 / 2.2) for v in (c.x, c.y, c.z))


def render(radiance, filename, scene=None, width=160, height=120, spp=16,
           seed=0, workers=None):
    """Render an image by calling radiance(scene, ray, depth, rng) for every
    sample of every pixel, average the samples, and save a PNG.

    radiance must be a top-level function (so worker processes can use it).
    """
    global _JOB
    import matplotlib.pyplot as plt

    scene = scene or cornell_box()
    cam = Camera(width, height)
    _JOB = (radiance, scene, cam, spp, seed)
    workers = workers or os.cpu_count() or 1
    t0 = time.time()
    rows = [None] * height
    if workers > 1 and sys.platform != "win32":
        with mp.get_context("fork").Pool(workers) as pool:
            for i, row in enumerate(pool.imap(_render_row, range(height))):
                rows[i] = row
                _progress(i + 1, height, t0)
    else:
        for y in range(height):
            rows[y] = _render_row(y)
            _progress(y + 1, height, t0)
    img = [[_tonemap(c) for c in row] for row in rows]
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    plt.imsave(filename, img)
    print(f"\nsaved {filename} ({width}x{height}, {spp} spp, "
          f"{time.time() - t0:.1f}s)")
    return rows


def _progress(done, total, t0):
    if done != total and done % max(1, total // 20):
        return
    print(f"\r  row {done}/{total}  {time.time() - t0:.1f}s", end="", flush=True)
