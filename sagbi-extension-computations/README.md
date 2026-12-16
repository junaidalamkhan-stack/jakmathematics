# SAGBI bases and extension of scalars: computations

This repository contains the computations reported in the manuscript
*SAGBI bases and extension of scalars* (version 8): the implementations of the
elimination method of Theorem 6.11 and the scripts that check the examples.
Theorem, example and equation numbers below refer to version 8 of the
manuscript.

The computations check examples. They are not part of any proof in the
manuscript.

## Software

All outputs in `outputs/` were produced in December 2026 (last run on 12 December 2026) with

* Singular 4.3.2 (64 bit, GMP 6.3.0, NTL 11.5.1, FLINT 3.0.1);
* Macaulay2 1.22 with the package `SubalgebraBases` distributed with it;
* Python 3.13.18 (standard library only);

on Ubuntu 24.04.5 LTS, where `apt-get install singular macaulay2` installs both
computer algebra systems. The complete run takes a few seconds (3.5 s on the machine above).

## Layout

```
run_all.sh                 runs every script and writes outputs/
singular/lociCD.lib        Singular library: algorithm of Theorem 6.11
singular/examples_CD.sing  Theorem 6.11 on the examples of Example 6.12
singular/verify_examples.sing
singular/zero_degree_case.sing  Theorem 6.11 when no basis element has positive x_i-degree
macaulay2/lociCD.m2        independent Macaulay2 implementation of Theorem 6.11
macaulay2/crosscheck_CD.m2 check of the output of Theorem 6.11 by subduction
macaulay2/verify_flatness.m2
python/coeff_ideals.py     coefficient ideals by enumeration of formula (2.1)
outputs/                   outputs of the last run (12 December 2026)
```

## What each script checks

| Script | Output | Checks |
|---|---|---|
| `python/coeff_ideals.py` | `coeff_ideals.out` | Coefficient ideals of Examples 2.6 and 2.7, by enumerating formula (2.1) over Z and Z/18Z. In the Z/18Z table the value 18 denotes the zero ideal (a gcd with 18). |
| `singular/verify_examples.sing` | `verify_examples.out` | (A) Example 3.14: (ax+y)^d modulo a^2 in characteristic 0, 2, 3, 5, 7. (B) The annihilators used in Proposition 4.2(i) for k[a,b]/(ab), and a not in (a)^2. (C) An idempotent annihilator in k[a]/(a^2-a). (D) Algebraic independence of ax+y and bx+z over k[a,b] (the example after Proposition 5.3). (E) SAGBI bases of k[x,xy] and k[x+y,xy] (Example 5.10). |
| `macaulay2/verify_flatness.m2` | `verify_flatness.out` | (F) Koszul homology for Example 5.10. (G) k[x,y] is free of rank 2 over k[x+y,xy]. (H) Number of generators and Fitting ideal of k[t] over the cusp k[t^2,t^3], so that the flat locus is the complement of the origin (Proposition 5.9). |
| `singular/lociCD.lib` with `singular/examples_CD.sing` | `examples_CD.out` | The ideals C_i, D_i^(e), D_i and the bound e0 of Theorem 6.11 for the examples of Example 6.12. |
| `singular/zero_degree_case.sing` | `zero_degree_case.out` | Theorem 6.11 for R = Q[y] in Q[x,y] and x_i = x: no Groebner basis element has positive degree in x, and the output is C_x = D_x = 0 with e0 = 0, as stated after Theorem 6.11. |
| `macaulay2/lociCD.m2` | `lociCD_m2.out` | The same computation in Macaulay2; the results agree with the Singular output. |
| `macaulay2/crosscheck_CD.m2` | `crosscheck_CD.out` | For each computed generator r of C_i, the normal form of r*x_i under SAGBI subduction is 0, so r*x_i lies in R; negative controls give nonzero normal forms. |

## Running

```
sh run_all.sh
```

This overwrites the files in `outputs/`. To compare with the outputs shipped
here, run it in a copy and use `diff -r`. Individual scripts are run from their
own directory, for example `cd singular && Singular -q examples_CD.sing`.

## Using the Singular implementation of Theorem 6.11

1. Work in a ring whose first variable is x_i and whose ordering is the block
   order `(dp(1),dp(N-1))`, so that degrees in x_i are compared first.
2. Form I = (z_1 - g_1, ..., z_s - g_s) + J. If there are other variables x_j,
   first eliminate them with `eliminate` in a larger ring and map the result
   with `imap`.
3. Call `CDfromIprime(I, emax)`. It returns a list containing
   * the presentation ideal of R in k[z,a],
   * the list of ideals D^(1) = C_i, ..., D^(emax),
   * the ideal D_i,
   * the stabilization bound e0.

   `showCD(L, name)` prints the result.

## Scope and limitations

* The coefficient ring must be a field k, or an affine algebra k[a]/J, with the
  variables a and the generators of J entered as part of the input. Other
  coefficient rings are not supported.
* All computations were run over Q.
* The implementations were tested on the examples of the manuscript; they have
  not been tested systematically on large inputs.

## Citation and licence

Please cite the manuscript when using this code. Author: Junaid Alam Khan,
Department of Mathematical Sciences, Institute of Business Administration,
Karachi (jakhan@iba.edu.pk). No licence has been chosen yet; until one is
added, all rights are reserved.
