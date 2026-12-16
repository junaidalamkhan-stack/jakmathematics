#!/bin/sh
# Reproduce all computations of "SAGBI bases and extension of scalars" (version 8).
# Run from the top directory of this package.  Outputs are written to outputs/.
set -e
cd "$(dirname "$0")"
python3 python/coeff_ideals.py                         > outputs/coeff_ideals.out
(cd singular && Singular -q verify_examples.sing)      > outputs/verify_examples.out
(cd singular && Singular -q examples_CD.sing)          > outputs/examples_CD.out
(cd singular && Singular -q zero_degree_case.sing)     > outputs/zero_degree_case.out
(cd macaulay2 && M2 --script verify_flatness.m2)       > outputs/verify_flatness.out 2>&1
(cd macaulay2 && M2 --script lociCD.m2)                > outputs/lociCD_m2.out 2>&1
(cd macaulay2 && M2 --script crosscheck_CD.m2)         > outputs/crosscheck_CD.out 2>&1
echo "All computations finished; see outputs/."
