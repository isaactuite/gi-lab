"""Exercise 1: Monte Carlo integration
=====================================

Goal: see why path-traced images are noisy, and how fast the noise goes away.

The integral of f(x) = 4 / (1 + x^2) from 0 to 1 is exactly pi.
Monte Carlo estimate: pick n random points x_i uniformly in [0, 1] and average
f(x_i). (For a general interval [a, b] you'd multiply by (b - a), or
equivalently divide each sample by its pdf, which is 1 / (b - a).)

Your task: implement `estimate`.

Then run:   python -m gi.ex1_monte_carlo
It prints the average error for n = 10 ... 1,000,000 and saves
out/ex1_error.png, a log-log plot of error vs. n.

What you should see: the error falls along the 1/sqrt(n) line.
100x more samples only makes the error 10x smaller.

Questions to be able to answer afterwards (likely Q&A material):
  * Why does a renderer with 4x more samples per pixel look only 2x less noisy?
  * Why is the estimate "unbiased", and what does that mean?
"""
import math
import random


def f(x):
    return 4.0 / (1.0 + x * x)


def estimate(f, n, rng):
    """Monte Carlo estimate of the integral of f over [0, 1] using n samples.
    Use rng.random() for uniform random numbers in [0, 1)."""
    sum1=0
    for i in range(n):
        sum1+=f(rng.random())
    return sum1/n

    


def main():
    import matplotlib.pyplot as plt
    import os

    rng = random.Random(1)
    ns = [10, 100, 1_000, 10_000, 100_000, 1_000_000]
    trials = 20
    errors = []
    print(f"{'n':>10} {'mean |error|':>14}")
    for n in ns:
        trials_n = trials if n < 1_000_000 else 5
        err = sum(abs(estimate(f, n, rng) - math.pi)
                  for _ in range(trials_n)) / trials_n
        errors.append(err)
        print(f"{n:>10} {err:>14.6f}")

    os.makedirs("out", exist_ok=True)
    plt.figure(figsize=(5, 4))
    plt.loglog(ns, errors, "o-", label="measured error")
    plt.loglog(ns, [errors[0] * math.sqrt(ns[0] / n) for n in ns], "--",
               label=r"$\propto 1/\sqrt{n}$")
    plt.xlabel("samples n")
    plt.ylabel("mean |error|")
    plt.legend()
    plt.tight_layout()
    plt.savefig("out/ex1_error.png", dpi=130)
    print("saved out/ex1_error.png")


if __name__ == "__main__":
    main()
