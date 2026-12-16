-- Independent check (Macaulay2 SubalgebraBases): each generator r of C_i computed
-- by lociCD.lib satisfies r*x_i in R, tested by subduction against a SAGBI basis.
needsPackage "SubalgebraBases";
test = (S, gens', r, xi) -> (
    A := subring gens';
    SB := sagbi A;
    f := r * xi;
    nf := subduction(SB, f);
    print(toString(r) | " * " | toString(xi) | "  -> normal form " | toString(nf));
);
S = QQ[x, MonomialOrder=>Lex];
-- cusp: C = (x^2, x^3)
test(S, {x^2, x^3}, x^2, x); test(S, {x^2, x^3}, x^3, x);
-- k[x^3, x^4+x]: C contains z1+1 = x^3+1 and z2^2 = (x^4+x)^2
test(S, {x^3, x^4+x}, x^3+1, x); test(S, {x^3, x^4+x}, (x^4+x)^2, x);
-- negative control: 1 is not in C for the cusp (x not in R)
test(S, {x^2, x^3}, 1_S, x);
T = QQ[x,y, MonomialOrder=>Lex];
-- blow-up chart: C_y = (x)
test(T, {x, x*y}, x, y);
test(T, {x, x*y}, 1_T, y);
