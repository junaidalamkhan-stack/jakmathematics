-- (F) Koszul homology for the blow-up chart k[x,xy] in k[x,y]: Tor_1^R(k[x,y], R/m) at
--     m = (x, xy) and at the maximal ideal (x, xy-1) (a point of V(u) cap D(v))
S = QQ[x,y];
print("H_1 Koszul(x, xy):   " | toString prune homology(1, koszul matrix{{x, x*y}}));
print("H_1 Koszul(x, xy-1): " | toString prune homology(1, koszul matrix{{x, x*y-1}}));
-- (G) symmetric polynomials: k[x,y] is free of rank 2 over R2 = k[e1,e2]
R2 = QQ[e1,e2, Degrees=>{1,2}]; phi = map(S, R2, {x+y, x*y});
M = pushForward(phi, S^1);
print("k[x,y] as R2-module: " | toString M | ", free: " | toString isFreeModule prune M | ", rank " | toString rank M);
-- (H) cusp: k[x] over R = k[u,v]/(u^3-v^2), u=x^2, v=x^3; minimal generators and freeness
T = QQ[t]; Rc = QQ[u,v, Degrees=>{2,3}]/(u^3-v^2); psi = map(T, Rc, {t^2, t^3});
N = prune pushForward(psi, T^1);
print("k[t] over the cusp: " | toString N | ", number of generators " | toString numgens N);
print("Fitting ideal Fitt_1 (rank-1 locus): " | toString fittingIdeal(1, N));
