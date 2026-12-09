"""Exercise 5: Ambient occlusion
==============================

Goal: understand the cheap trick studios used before full GI, and see
exactly what it gets wrong.

Ambient occlusion (AO) asks a purely geometric question for each visible
point: "what fraction of the hemisphere above me is NOT blocked by nearby
geometry?" Corners, creases and the ground under objects come out darker.
Lighters multiplied this into their lighting to fake soft indirect shadows.

Your task: implement `ambient_occlusion(scene, ray, depth, rng)` -> Vec.
It has the same signature as `radiance` in ex4, so the same renderer runs it.

Steps:
  1. Intersect the camera ray. Missed: return black.
  2. At the hit point, shoot AO_SAMPLES rays into the hemisphere around
     the normal (reuse your sampler from ex2 + orthonormal_basis).
  3. Count the rays that hit nothing within AO_DISTANCE
     (scene.intersect(...) is None, or hit.t > AO_DISTANCE).
  4. Return a gray Vec(a, a, a), with a = unoccluded fraction.

Think about which sampler to use. With cosine-weighted samples, the plain
fraction is the usual "cosine-weighted AO". With uniform samples, it isn't.
Why?

Run:   python -m gi.ex5_ambient_occlusion   (--spp, --size, --distance)
Then compare out/ex5_ao.png with your ex4 image.

What you should see: AO gets contact shadows and dark corners roughly right.
But it has no color bleeding, ignores where the light actually is (the
ceiling right next to the light gets dark corners anyway), and depends on an
arbitrary AO_DISTANCE. Try a few distances.

Q&A material: why is AO "not real GI", and why did studios use it anyway?
(Speed, it's noise-free with fewer samples, and lighters could control it.)
"""
import argparse

from scaffold.vec import Vec, BLACK, orthonormal_basis
from scaffold.scene3d import Ray, render, cornell_box
from gi.ex2_hemisphere_sampling import sample_cosine_hemisphere, sample_uniform_hemisphere

AO_SAMPLES = 16
AO_DISTANCE = 40.0   # the box is about 100 units wide


def ambient_occlusion(scene, ray, depth, rng):
    """Gray Vec: fraction of the hemisphere at the hit point that is open."""
    # TODO
    raise NotImplementedError


def main():
    global AO_DISTANCE
    ap = argparse.ArgumentParser()
    ap.add_argument("--spp", type=int, default=4)
    ap.add_argument("--size", type=int, default=160)
    ap.add_argument("--distance", type=float, default=AO_DISTANCE)
    args = ap.parse_args()
    AO_DISTANCE = args.distance
    render(ambient_occlusion, "out/ex5_ao.png", scene=cornell_box(mirror_sphere=False),
           width=args.size, height=args.size * 3 // 4, spp=args.spp)


if __name__ == "__main__":
    main()
