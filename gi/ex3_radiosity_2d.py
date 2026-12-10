"""Exercise 3: Radiosity in 2D
============================

Goal: understand radiosity, the first practical global illumination method
(Goral et al. 1984), and watch light fill a scene one bounce at a time.

Idea: cut every surface into small patches (here: segments of the 2D box).
Assume all surfaces are perfectly diffuse. Then each patch i has one number
(per color channel): its radiosity B_i, the light power leaving it per unit
length. Light balance gives one equation per patch:

    B_i = E_i + rho_i * sum_j F_ij * B_j

    E_i     light emitted by patch i (only nonzero for the light)
    rho_i   albedo (fraction of incoming light reflected), per channel
    F_ij    form factor: the fraction of light leaving patch i that arrives
            at patch j. It depends only on geometry.

In matrix form B = E + rho * (F @ B), a linear system.

Your tasks:
  1. form_factor_matrix(segments) -> numpy array F of shape (N, N).
     In 2D, for small patches, use the "flatland" form factor:

         F_ij ~ cos(theta_i) * cos(theta_j) / (2 * r) * length_j

     r        distance between the midpoints of i and j
     theta_i  angle between i's normal and the direction i -> j
     theta_j  angle between j's normal and the direction j -> i
     F_ij = 0 if i == j, if either cosine is <= 0 (the patches face away
     from each other), or if something is in between
     (use scene2d.visible(i, j, segments)).

     Sanity check that main() prints: in a closed box, all light leaving a
     patch lands somewhere, so each row of F should sum to roughly 1.
     (Not exactly, because the midpoint approximation is crude for patches
     that touch, such as at corners.)

  2. solve(segments, F, iterations) -> list of radiosity arrays.
     Start with B = E (only the light is bright) and repeat
         B = E + rho * (F @ B)
     Store B after every iteration. Use numpy: build E and rho as (N, 3)
     arrays from the segments' .emission and .albedo.

Then run:   python -m gi.ex3_radiosity_2d
It saves out/ex3_radiosity.png showing iterations 0, 1, 2, 3 and 50.

What you should see: after iteration 1 only surfaces that see the light
directly are lit (direct lighting) and the area under the block is black.
Each further iteration adds one bounce. Red and blue light bleeds onto the
floor and the block, and the shadow fills in. This is exactly the
difference between "direct lighting" and "global illumination".

Q&A material:
  * Why can't classic radiosity render a mirror or a glossy highlight?
  * Why is the solution view-independent, and why was that attractive?
  * What does the cost of computing F grow like with the number of patches?
"""
import numpy as np
import math

from scaffold import scene2d


def form_factor_matrix(segments):
    """F[i, j] = fraction of light leaving segment i that arrives at segment j."""
    N = len(segments)
    F = np.zeros((N, N))

    for i in range(len(segments)):
        for j in range(len(segments)):
            if i == j:
                continue

            d = segments[j].mid - segments[i].mid
            r = np.linalg.norm(d)
            d = d/r
            cos_i = np.dot(segments[i].normal, d)
            cos_j = np.dot(segments[j].normal, -d)
            if (cos_i <= 0 or cos_j <= 0):
                continue
            if not scene2d.visible(i, j, segments):
                continue

            Fij = ((cos_i*cos_j)/(2*r)) * segments[j].length
            F[i][j] = Fij
    return F




def solve(segments, F, iterations):
    """Iterate B = E + rho * (F @ B), starting from B = E.
    Returns a list [B_0, B_1, ..., B_iterations], each of shape (N, 3)."""
    N = len(F)
    E = np.array([s.emission for s in segments])
    rho = np.array([s.albedo for s in segments])
    B = E
    ans = [B]
    for i in range(iterations):
        B = E + rho * (F@B)
        ans.append(B)
        print(ans)

    return ans


def main():
    segs = scene2d.box_2d(n_per_wall=24)
    print(f"{len(segs)} patches, computing form factors ...")
    F = form_factor_matrix(segs)
    sums = F.sum(axis=1)
    print(f"row sums of F: min {sums.min():.3f}, mean {sums.mean():.3f}, "
          f"max {sums.max():.3f}  (should be around 1)")

    Bs = solve(segs, F, 50)
    panels = [(Bs[k], f"iteration {k}") for k in (0, 1, 2, 3)]
    panels.append((Bs[-1], "iteration 50 (converged)"))
    scene2d.save_panels(segs, panels, "out/ex3_radiosity.png", exposure=1.0)

    floor = [i for i, s in enumerate(segs) if s.normal[1] == 1 and s.mid[1] < .01]
    print("floor brightness (mean over channels):",
          " ".join(f"it{k}={Bs[k][floor].mean():.3f}" for k in (1, 2, 3, 50)))


if __name__ == "__main__":
    main()
