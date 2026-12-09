"""Exercise 4: A path tracer
=========================

Goal: implement the heart of a modern film renderer, a Monte Carlo solution
of the rendering equation (Kajiya 1986):

    L_out(x, w_o) = L_emit(x, w_o)
                    + integral over hemisphere of  f(w_i, w_o) * L_in(x, w_i) * cos(theta_i) dw_i

For a diffuse surface the BRDF is f = albedo / pi.

The path tracing idea: estimate that integral with ONE random sample, and get
L_in by tracing a ray in that direction, which hits another surface where you
do the same thing again. That recursion is a random light path from the
camera, bouncing around the scene.

Your task: implement `radiance(scene, ray, depth, rng)` -> Vec (RGB).

Steps:
  1. hit = scene.intersect(ray). If None, the ray escaped: return black.
  2. m = hit.material. Every surface contributes its own m.emission.
  3. If depth >= MAX_BOUNCES, stop: return just the emission.
  4. Diffuse surface (m.kind == "diffuse"):
       - sample a direction with your sample_cosine_hemisphere from ex2,
       - turn it into world space around hit.normal
         (scaffold.vec.orthonormal_basis gives the frame),
       - recurse: incoming = radiance(scene, Ray(hit.point, new_dir), depth + 1, rng)
       - return emission + (the Monte Carlo estimate) = ?
         Work it out on paper: f * L_in * cos(theta) / pdf with
         f = albedo / pi and pdf = cos(theta) / pi. A lot cancels!
  5. Mirror (m.kind == "mirror"): there's only one direction light can come
     from, scaffold.vec.reflect(ray.d, hit.normal). No sampling needed:
     return emission + albedo * radiance(that ray, depth + 1).
  6. Optional, once it works: Russian roulette. After a few bounces,
     continue the path only with probability p (e.g. the max albedo) and
     divide what you return by p. That keeps the image unbiased but stops
     wasting time on long, dim paths. Then you can raise MAX_BOUNCES a lot.

Note: colors multiply component-wise: Vec * Vec.

Run:
    python -m gi.ex4_path_tracer                       # one image
    python -m gi.ex4_path_tracer --spp 64 --size 200   # less noise, slower
    python -m gi.ex4_path_tracer --compare             # slide material

--compare renders bounce counts 1, 2, 3, 8 and sample counts 4, 16, 64, 256.
Those two rows of images make good slides. Images go into out/.

Python is slow, so start small (the default 160x120 at 16 spp takes a few
seconds to a minute, depending on your CPU). All cores are used.

What you should see:
  * MAX_BOUNCES = 1: direct light only. Hard, black shadows, black ceiling.
  * 2-3 bounces: the ceiling lights up, colored light bleeds from the walls
    onto the balls and floor.
  * more samples: same image, less noise, at the 1/sqrt(n) rate from ex1.

Q&A material:
  * Why is the image noisy, and why does doubling the samples not halve it?
  * Where in your code is the rendering equation?
  * Why is a small light source much noisier than a big one?
    (Try making the light sphere smaller in scaffold/scene3d.py.) The
    standard fix is "next event estimation": also send a ray straight to
    the light at every bounce. That's a good stretch goal.
"""
import argparse

from scaffold.vec import Vec, BLACK, orthonormal_basis, reflect
from scaffold.scene3d import Ray, render, cornell_box
from gi.ex2_hemisphere_sampling import sample_cosine_hemisphere

MAX_BOUNCES = 5


def radiance(scene, ray, depth, rng):
    """Light (RGB Vec) arriving along `ray`. depth = bounces so far."""
    # TODO
    raise NotImplementedError


def main():
    global MAX_BOUNCES
    ap = argparse.ArgumentParser()
    ap.add_argument("--spp", type=int, default=16, help="samples per pixel")
    ap.add_argument("--size", type=int, default=160, help="image width")
    ap.add_argument("--bounces", type=int, default=MAX_BOUNCES)
    ap.add_argument("--compare", action="store_true")
    args = ap.parse_args()
    w, h = args.size, args.size * 3 // 4

    if not args.compare:
        MAX_BOUNCES = args.bounces
        render(radiance, f"out/ex4_b{MAX_BOUNCES}_spp{args.spp}.png",
               width=w, height=h, spp=args.spp)
        return

    for b in (1, 2, 3, 8):
        MAX_BOUNCES = b
        render(radiance, f"out/ex4_bounces_{b}.png", width=w, height=h, spp=64)
    MAX_BOUNCES = 5
    for spp in (4, 16, 64, 256):
        render(radiance, f"out/ex4_spp_{spp}.png", width=w, height=h, spp=spp)


if __name__ == "__main__":
    main()
