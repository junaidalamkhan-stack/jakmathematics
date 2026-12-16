-- lociCD.m2 : independent Macaulay2 implementation of Theorem 6.11
-- CD(Ip, xi, emax): Ip = I cap k[x_i,z,a] in a ring whose first variable is x_i,
-- with block order {1, rest}; returns (presentation, list of D^(e), D, e0).
CD = (Ip, emax) -> (
    S := ring Ip; xi := S_0;
    G := flatten entries gens gb Ip;
    deg0 := select(G, g -> degree(xi, g) == 0);
    pos := select(G, g -> degree(xi, g) >= 1);
    lcs := apply(pos, g -> (degree(xi, g), (topCoefficients g)#1));
    pres := ideal(deg0 | {0_S});
    De := apply(1..emax, e -> trim(pres + ideal({0_S} | apply(select(lcs, p -> p#0 <= e), p -> sub(p#1, S)))));
    e0 := if #lcs == 0 then 0 else max apply(lcs, p -> p#0);
    (trim pres, toList De, last De, e0)
);
showCD = (name, L) -> (
    print("---- " | name);
    print("  presentation: " | toString first entries gens L#0);
    scan(#(L#1), e -> print("  D^(" | toString(e+1) | "): " | toString first entries gens (L#1)#e));
    print("  e0 = " | toString L#3);
);
-- cusp
S1 = QQ[x, z1, z2, MonomialOrder => {1, 2}];
showCD("cusp k[x^2,x^3]", CD(ideal(z1 - x^2, z2 - x^3), 3));
-- blow-up chart, variable y (eliminate x first)
B = QQ[x, y, z1, z2];
Ipy = eliminate(x, ideal(z1 - x, z2 - x*y));
S2 = QQ[y, z1, z2, MonomialOrder => {1, 2}];
showCD("k[x,xy], variable y", CD(sub(Ipy, S2), 3));
-- symmetric polynomials, variable x
B3 = QQ[x, y, z1, z2];
Ipx = eliminate(y, ideal(z1 - x - y, z2 - x*y));
S3 = QQ[x, z1, z2, MonomialOrder => {1, 2}];
showCD("k[x+y,xy], variable x", CD(sub(Ipx, S3), 3));
-- A = k[a,b]/(ab), R = A[ax]
S4 = QQ[x, z, a, b, MonomialOrder => {1, 3}];
showCD("A[ax] over k[a,b]/(ab)", CD(ideal(z - a*x, a*b), 3));
-- k[x^3, x^4+x]
S7 = QQ[x, z1, z2, MonomialOrder => {1, 2}];
showCD("k[x^3,x^4+x]", CD(ideal(z1 - x^3, z2 - x^4 - x), 4));
