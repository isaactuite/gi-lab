"""Exercise 6 (optional): Photon mapping in 2D
===========================================

Goal: understand photon mapping (Jensen, 1996), the method that sends light
FROM the lights instead of from the camera, and check it against your
radiosity solution from ex3.

Two passes:
  1. Photon pass: shoot many "photons" from the light. Each carries a share
     of the light's power. When it hits a surface, store it there (the
     "photon map"), then either bounce it on (diffuse direction) or absorb it.
  2. Estimate pass: the light arriving at a surface ~ the photon power that
     landed nearby, divided by the size of the area you looked in.

Same 2D box as ex3. Your tasks:

  1. sample_cosine_2d(rng) -> angle in (-pi/2, pi/2) relative to the normal,
     distributed with pdf cos(angle) / 2. That's a diffuse (Lambertian)
     reflection in flatland. Hint: the angle is asin(u) for u uniform in
     [-1, 1]. Why does that work?

  2. trace_photons(segments, n, rng) -> list of (segment_index, point, power)
     For each of n photons:
       - pick a light segment (they're all the same length, so uniformly),
         a uniform point on it, and a cosine direction around its normal
         (rotate the normal by the angle).
       - power = (total light power) / n, an RGB numpy array, where
         total light power = sum over light segments of emission * length.
       - loop: cast the ray with scene2d.intersect_2d(origin, dir, segs, skip=i)
         where i is the segment it's leaving. Store (index hit, point, power).
         Then Russian roulette: continue with probability p = mean of that
         segment's albedo, and scale the power by albedo / p so nothing is
         lost on average. If it continues, pick a new cosine direction around
         the hit segment's normal.

  3. estimate_radiosity(segments, photons) -> (N, 3) array.
     The simplest density estimate: sum the photon power that landed on each
     segment and divide by its length. That's the incoming light per unit
     length. Then  B_j = E_j + rho_j * incoming_j.
     (Real photon mappers use the k nearest photons in 3D instead of fixed
     bins; you can try that as a stretch goal.)

Run:   python -m gi.ex6_photon_map_2d
Saves out/ex6_photons.png: the photons, the photon map estimate, and (if
ex3 works) the radiosity solution next to it, plus their average difference.

What you should see: with enough photons, the two methods agree. They solve
the same equation in opposite directions. Fewer photons gives blotchy
noise: the density-estimation error that photon mapping is known for.

Q&A material:
  * Why is photon mapping good at caustics (light focused by glass or a
    curved mirror), where a path tracer from the camera struggles?
  * What's the trade-off of the gather radius / bin size? (Big: blurry and
    biased. Small: noisy.)
"""
import math
import random

import numpy as np

from scaffold import scene2d


def sample_cosine_2d(rng):
    """Angle (radians) from the normal, with pdf cos(angle) / 2."""
    # TODO
    raise NotImplementedError


def rotate(v, angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def trace_photons(segments, n, rng):
    """Shoot n photons. Returns a list of (segment_index, point, power)."""
    # TODO
    raise NotImplementedError


def estimate_radiosity(segments, photons):
    """Radiosity per segment, shape (N, 3), from the stored photons."""
    # TODO
    raise NotImplementedError


def main():
    segs = scene2d.box_2d(n_per_wall=24)
    rng = random.Random(6)
    n = 20_000
    print(f"tracing {n} photons ...")
    photons = trace_photons(segs, n, rng)
    B_pm = estimate_radiosity(segs, photons)
    points = np.array([p for _, p, _ in photons[:5000]])

    panels = [(np.zeros((len(segs), 3)), "photon hits (first 5000)", points),
              (B_pm, f"photon map, {n} photons")]
    try:
        from gi.ex3_radiosity_2d import form_factor_matrix, solve
        B_rad = solve(segs, form_factor_matrix(segs), 50)[-1]
        panels.append((B_rad, "radiosity (ex3)"))
        diff = np.abs(B_pm - B_rad).mean() / B_rad.mean()
        print(f"average difference to radiosity: {100 * diff:.1f}% "
              "(goes down with more photons)")
    except NotImplementedError:
        print("(finish ex3 to compare with radiosity)")
    scene2d.save_panels(segs, panels, "out/ex6_photons.png")


if __name__ == "__main__":
    main()
