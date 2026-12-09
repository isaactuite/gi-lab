"""Tiny 3D vector class. Plain Python floats are faster than numpy for
one-ray-at-a-time code like a path tracer.

    a = Vec(1, 2, 3)
    a + b, a - b, a * 2.0, a * b (component-wise, e.g. color * albedo)
    a.dot(b), a.cross(b), a.norm(), a.length()
"""
import math


class Vec:
    __slots__ = ("x", "y", "z")

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x, self.y, self.z = float(x), float(y), float(z)

    def __add__(self, o):
        return Vec(self.x + o.x, self.y + o.y, self.z + o.z)

    def __sub__(self, o):
        return Vec(self.x - o.x, self.y - o.y, self.z - o.z)

    def __mul__(self, o):
        if isinstance(o, Vec):  # component-wise, used for colors
            return Vec(self.x * o.x, self.y * o.y, self.z * o.z)
        return Vec(self.x * o, self.y * o, self.z * o)

    __rmul__ = __mul__

    def __truediv__(self, s):
        return Vec(self.x / s, self.y / s, self.z / s)

    def __neg__(self):
        return Vec(-self.x, -self.y, -self.z)

    def dot(self, o):
        return self.x * o.x + self.y * o.y + self.z * o.z

    def cross(self, o):
        return Vec(self.y * o.z - self.z * o.y,
                   self.z * o.x - self.x * o.z,
                   self.x * o.y - self.y * o.x)

    def length(self):
        return math.sqrt(self.dot(self))

    def norm(self):
        return self / self.length()

    def max_component(self):
        return max(self.x, self.y, self.z)

    def __repr__(self):
        return f"Vec({self.x:.4g}, {self.y:.4g}, {self.z:.4g})"


BLACK = Vec(0, 0, 0)


def orthonormal_basis(n):
    """Two unit vectors t, b so that (t, b, n) is an orthonormal frame.
    Use it to turn a direction sampled around +z into world space:

        world = t * d.x + b * d.y + n * d.z
    """
    a = Vec(0, 1, 0) if abs(n.x) > 0.1 else Vec(1, 0, 0)
    t = a.cross(n).norm()
    b = n.cross(t)
    return t, b


def reflect(d, n):
    """Mirror direction d about normal n."""
    return d - n * (2.0 * d.dot(n))
