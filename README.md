# GI Lab: global illumination, one algorithm at a time

Small exercises for the "How to Make a Pixar Movie" seminar talk on
**Global Illumination**. You write only the interesting part of each
algorithm. Everything else (vector math, ray intersection, the 2D/3D scenes,
plotting, the multi-core renderer) is in `scaffold/`.

## Setup

```bash
cd gi-lab
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Run every exercise **from the `gi-lab` folder** as a module, e.g.
`python -m gi.ex1_monte_carlo`. Results go into `out/`.

## The exercises

Each file in `gi/` starts with a long docstring explaining the idea, your
task, what you should see, and likely Q&A questions. Look for `# TODO`.

| # | File | You implement | You'll understand | For the slides |
|---|------|---------------|-------------------|----------------|
| 1 | `ex1_monte_carlo.py` | a Monte Carlo estimator | why renders are noisy; the 1/√n rule | error-vs-samples plot |
| 2 | `ex2_hemisphere_sampling.py` | uniform + cosine hemisphere sampling | importance sampling | sample distributions |
| 3 | `ex3_radiosity_2d.py` | form factors + iterative solve | radiosity; "one iteration = one bounce" | light filling the box, bounce by bounce |
| 4 | `ex4_path_tracer.py` | `radiance()`, the recursive core | the rendering equation, path tracing | bounce and sample comparisons (`--compare`) |
| 5 | `ex5_ambient_occlusion.py` | ambient occlusion | what AO fakes and what it misses | AO vs. real GI |
| 6 | `ex6_photon_map_2d.py` | photon tracing + density estimate | photon mapping; why it agrees with radiosity | photons vs. radiosity |

Order matters: ex4 and ex5 reuse your sampler from ex2, and ex6 compares
against ex3.

Rough time: ex1–2 one evening, ex3 one evening, ex4–5 one or two evenings,
ex6 optional.

## Things to try once it works

- **ex4:** add Russian roulette, then raise the bounce limit to 50 and see
  what happens to render time.
- **ex4:** shrink the light in `scaffold/scene3d.py` (the sphere's y offset
  `.75` controls its size) and watch the noise explode. Then add *next event
  estimation* (a shadow ray to the light at each bounce). This is what makes
  production path tracers practical.
- **ex3:** double `n_per_wall` and time the form-factor step. That's the
  O(N²) problem that kept radiosity out of film production.
- **ex6:** fewer photons (2,000) vs. more (200,000). Then replace per-segment
  bins with a k-nearest-photons estimate.

## Reading alongside

- Kajiya, *The Rendering Equation* (SIGGRAPH 1986)
- Goral et al., *Modeling the Interaction of Light Between Diffuse Surfaces* (1984)
- Jensen, *Realistic Image Synthesis Using Photon Mapping* (2001)
- Christensen & Jarosz, *The Path to Path-Traced Movies* (2016): the history
  of how Pixar and others moved to path tracing
- *Physically Based Rendering*, free at pbr-book.org: Monte Carlo and light
  transport chapters
- smallpt by Kevin Beason: a full GI path tracer in 99 lines of C++. Compare
  it with your ex4 after you finish (the 3D scene here is based on it).

## Using Claude Code here

`CLAUDE.md` tells Claude Code to act as a tutor: it will freely help with
the scaffold, but for `gi/` it gives hints instead of solutions unless you
explicitly ask. Good prompts:

- "My ex4 image is too dark. Don't fix it, ask me questions."
- "Explain why the cos/pdf terms cancel in cosine sampling."
- "Quiz me on radiosity like a seminar examiner would."
- "Check my ex3 solution for mistakes, but don't rewrite it."
