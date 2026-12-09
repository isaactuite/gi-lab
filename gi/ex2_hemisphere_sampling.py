"""Exercise 2: Sampling the hemisphere (importance sampling)
==========================================================

Goal: learn the two sampling functions every path tracer uses, and see how
choosing samples cleverly reduces noise without adding samples.

In rendering we integrate over directions w in the hemisphere above a
surface (normal = +z here). The Monte Carlo estimator is

    integral of g(w) dw  ~  (1/n) * sum of g(w_i) / pdf(w_i)

where pdf(w) is the probability density (per steradian) of the sampled
direction.

Your tasks:
  1. sample_uniform_hemisphere: every direction equally likely.
     pdf = 1 / (2 pi), since the hemisphere is 2 pi steradians.
  2. sample_cosine_hemisphere: directions near the normal more likely,
     pdf = cos(theta) / pi.
     Hint: pick a uniform random point on the unit disk, then project it
     up onto the hemisphere (z = sqrt(1 - x^2 - y^2)). This is "Malley's
     method"; it's worth understanding why it gives a cosine distribution.
  3. estimate: the estimator above.

Both samplers return (direction, pdf) with direction a unit Vec, z >= 0.
They work in a local frame where the surface normal is +z. Exercise 4 turns
them into world space with scaffold.vec.orthonormal_basis.

Then run:   python -m gi.ex2_hemisphere_sampling
It checks your samplers, compares the noise of both, and saves
out/ex2_samples.png (samples seen from above).

What you should see: for g(w) = cos(theta), the cosine sampler has ZERO
noise. Every single sample gives exactly pi. That's perfect importance
sampling: the pdf has the same shape as the integrand. For the second
integrand (cosine times a sky with a bright spot) the cosine sampler is
still less noisy, but not perfect.

Q&A material: what is importance sampling, and why does a diffuse surface's
cos(theta) term make cosine sampling the natural choice?
"""
import math
import random

from scaffold.vec import Vec


def sample_uniform_hemisphere(rng):
    """Uniformly distributed direction on the +z hemisphere.
    Returns (Vec, pdf)."""
    x,y,z = 10,10,10
    while math.sqrt(x**2+y**2+z**2)>1:
        x=2*rng.random()-1
        y=2*rng.random()-1
        z=2*rng.random()-1
    

    v = Vec(x,y,abs(z))
    v = v.norm()

    return (v, 1/(2*math.pi))


def sample_cosine_hemisphere(rng):
    """Cosine-distributed direction on the +z hemisphere.
    Returns (Vec, pdf)."""
    x = 10
    y=10
    while (x**2+y**2 >1):
        x = 2*rng.random()-1
        y = 2*rng.random()-1
    
    z = math.sqrt(1-(x**2 + y**2))

    v = Vec(x,y,abs(z))
    
    return v,  v.z/math.pi


def estimate(g, sampler, n, rng):
    """Monte Carlo estimate of the integral of g(w) over the hemisphere."""
    sum1 = 0
    for i in range(n):
        w, pdf = sampler(rng)
        sum1+=g(w)
    return sum1/n


# --- integrands ------------------------------------------------------------

def cos_theta(w):
    return w.z


SUN = Vec(0.6, 0.0, 0.8).norm()


def cos_times_sky(w):
    """A sky that is dim everywhere with a bright spot around SUN."""
    sky = 1.0 + 30.0 * max(0.0, w.dot(SUN)) ** 40
    return w.z * sky


# --- checks and experiment -----------------------------------------------------

def _check(name, sampler, rng, expected_pdf, expect_mean_z):
    n = 50_000
    zs = 0.0
    for _ in range(n):
        w, pdf = sampler(rng)
        assert abs(w.length() - 1) < 1e-6, f"{name}: direction is not unit length"
        assert w.z >= 0, f"{name}: direction points below the surface"
        assert abs(pdf - expected_pdf(w)) < 1e-6, \
            f"{name}: pdf {pdf} doesn't match the formula ({expected_pdf(w)})"
        zs += w.z
    print(f"{name}: unit length ok, pdf ok, mean cos(theta) = {zs / n:.3f}"
          f" (should be ~{expect_mean_z:.3f})")


def main():
    import matplotlib.pyplot as plt
    import os

    rng = random.Random(2)
    _check("uniform", sample_uniform_hemisphere, rng,
           lambda w: 1 / (2 * math.pi), 1 / 2)
    _check("cosine ", sample_cosine_hemisphere, rng,
           lambda w: w.z / math.pi, 2 / 3)
    print()

    reference = estimate(cos_times_sky, sample_uniform_hemisphere, 400_000, rng)
    for g, name, truth in [(cos_theta, "cos(theta)", math.pi),
                           (cos_times_sky, "cos(theta) * sky", reference)]:
        print(f"integrand {name}: true value ~ {truth:.4f}")
        for sname, sampler in [("uniform", sample_uniform_hemisphere),
                               ("cosine ", sample_cosine_hemisphere)]:
            ests = [estimate(g, sampler, 64, rng) for _ in range(300)]
            mean = sum(ests) / len(ests)
            std = math.sqrt(sum((e - mean) ** 2 for e in ests) / len(ests))
            print(f"   {sname}: mean {mean:.4f}   noise (std dev, 64 samples) {std:.4f}")
        print()

    os.makedirs("out", exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.6))
    for ax, (title, sampler) in zip(axes, [("uniform", sample_uniform_hemisphere),
                                           ("cosine-weighted", sample_cosine_hemisphere)]):
        pts = [sampler(rng)[0] for _ in range(1500)]
        ax.scatter([p.x for p in pts], [p.y for p in pts], s=2)
        ax.add_patch(plt.Circle((0, 0), 1, fill=False))
        ax.set_aspect("equal")
        ax.set_title(f"{title} (seen from above)", fontsize=9)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig("out/ex2_samples.png", dpi=130)
    print("saved out/ex2_samples.png")


if __name__ == "__main__":
    main()
