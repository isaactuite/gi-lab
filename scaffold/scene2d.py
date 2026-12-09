"""2D ("flatland") scene for the radiosity and photon mapping exercises.

The scene is a 2D Cornell box: a 1x1 square with a red left wall, a blue
right wall, white floor/ceiling, a light in the middle of the ceiling, and a
white block floating in the middle that casts a shadow.

Every wall is cut into small straight segments ("patches"). Each Segment has:
    p0, p1     end points (numpy arrays of 2 floats)
    mid        midpoint
    length
    normal     unit normal, pointing to the side light leaves from
    albedo     RGB reflectance (numpy array of 3)
    emission   RGB emitted radiosity, power per unit length (numpy array of 3)
"""
import numpy as np

EPS = 1e-6


class Segment:
    def __init__(self, p0, p1, normal, albedo, emission=(0, 0, 0)):
        self.p0 = np.asarray(p0, float)
        self.p1 = np.asarray(p1, float)
        self.mid = (self.p0 + self.p1) / 2
        self.length = float(np.linalg.norm(self.p1 - self.p0))
        self.normal = np.asarray(normal, float)
        self.albedo = np.asarray(albedo, float)
        self.emission = np.asarray(emission, float)

    def point_at(self, u):
        """Point at fraction u in [0, 1] along the segment."""
        return self.p0 + (self.p1 - self.p0) * u


WHITE = (.75, .75, .75)
RED = (.75, .25, .25)
BLUE = (.25, .25, .75)
LIGHT_EMISSION = (8, 8, 8)


def _wall(a, b, n, normal, albedo, segs):
    a, b = np.asarray(a, float), np.asarray(b, float)
    for i in range(n):
        segs.append(Segment(a + (b - a) * i / n, a + (b - a) * (i + 1) / n,
                            normal, albedo))


def box_2d(n_per_wall=16, block=True):
    """The 2D Cornell box as a list of Segments."""
    segs = []
    _wall((0, 0), (1, 0), n_per_wall, (0, 1), WHITE, segs)     # floor
    _wall((0, 0), (0, 1), n_per_wall, (1, 0), RED, segs)       # left
    _wall((1, 0), (1, 1), n_per_wall, (-1, 0), BLUE, segs)     # right
    # ceiling, with the light in the middle
    k = max(1, n_per_wall // 4)
    _wall((0, 1), (.4, 1), k * 2, (0, -1), WHITE, segs)
    start = len(segs)
    _wall((.4, 1), (.6, 1), max(1, k // 2), (0, -1), WHITE, segs)
    for s in segs[start:]:
        s.albedo = np.zeros(3)
        s.emission = np.asarray(LIGHT_EMISSION, float)
    _wall((.6, 1), (1, 1), k * 2, (0, -1), WHITE, segs)
    if block:
        m = max(2, n_per_wall // 4)
        x0, x1, y0, y1 = .45, .75, .2, .45
        _wall((x0, y1), (x1, y1), m, (0, 1), WHITE, segs)    # top
        _wall((x0, y0), (x1, y0), m, (0, -1), WHITE, segs)   # bottom
        _wall((x0, y0), (x0, y1), m, (-1, 0), WHITE, segs)   # left
        _wall((x1, y0), (x1, y1), m, (1, 0), WHITE, segs)    # right
    return segs


def light_indices(segments):
    return [i for i, s in enumerate(segments) if s.emission.max() > 0]


# ---------------------------------------------------------------------------
# Ray casting in 2D

def intersect_2d(origin, direction, segments, skip=None):
    """Cast a ray. Returns (t, index) of the closest segment hit, or None.
    `skip` is a segment index to ignore (the one the ray starts on)."""
    best_t, best_i = np.inf, None
    ox, oy = origin
    dx, dy = direction
    for i, s in enumerate(segments):
        if i == skip:
            continue
        ex, ey = s.p1 - s.p0
        denom = dx * ey - dy * ex
        if abs(denom) < 1e-12:
            continue
        wx, wy = s.p0[0] - ox, s.p0[1] - oy
        t = (wx * ey - wy * ex) / denom
        u = (wx * dy - wy * dx) / denom
        if t > EPS and -EPS <= u <= 1 + EPS and t < best_t:
            best_t, best_i = t, i
    return None if best_i is None else (best_t, best_i)


def visible(i, j, segments):
    """True if the midpoints of segments i and j can see each other."""
    a, b = segments[i].mid, segments[j].mid
    d = b - a
    dist = np.linalg.norm(d)
    hit = intersect_2d(a, d / dist, segments, skip=i)
    if hit is None:
        return False
    return hit[1] == j or hit[0] >= dist - 1e-6


# ---------------------------------------------------------------------------
# Plotting

def _colors(values, exposure):
    v = np.clip(np.asarray(values, float) * exposure, 0, 1)
    return v ** (1 / 2.2)


def draw(ax, segments, values, title=None, exposure=1.0, photons=None):
    """Draw each segment in the color given by values[i] (RGB radiosity).
    photons: optional array of points (N, 2) to scatter on top."""
    cols = _colors(values, exposure)
    ax.set_facecolor("#202020")
    for s, c in zip(segments, cols):
        ax.plot([s.p0[0], s.p1[0]], [s.p0[1], s.p1[1]], color=c, lw=7,
                solid_capstyle="butt")
    if photons is not None and len(photons):
        p = np.asarray(photons)
        ax.scatter(p[:, 0], p[:, 1], s=4, c="yellow", alpha=.25, zorder=3)
    ax.set_xlim(-.05, 1.05)
    ax.set_ylim(-.05, 1.05)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    if title:
        ax.set_title(title, fontsize=9)


def save_panels(segments, panels, filename, exposure=1.0):
    """panels: list of (values, title) or (values, title, photons).
    Draws them side by side and saves a PNG."""
    import matplotlib.pyplot as plt
    import os
    fig, axes = plt.subplots(1, len(panels), figsize=(3 * len(panels), 3.3))
    axes = np.atleast_1d(axes)
    for ax, panel in zip(axes, panels):
        values, title = panel[0], panel[1]
        photons = panel[2] if len(panel) > 2 else None
        draw(ax, segments, values, title, exposure, photons)
    fig.tight_layout()
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    fig.savefig(filename, dpi=130)
    plt.close(fig)
    print(f"saved {filename}")
