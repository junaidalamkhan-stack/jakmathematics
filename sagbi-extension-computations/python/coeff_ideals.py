# Coefficient ideals R_E of monomial subalgebra A[x^2, 2xy, 3y^2] via eq. (2.1)
from math import gcd
from functools import reduce
gens=[((2,0),1),((1,1),2),((0,2),3)]
def reps(E):
    a,b=E; out=[]
    for i in range(a//2+1):
        j=a-2*i
        if j<0 or (b-j)<0 or (b-j)%2: continue
        out.append((i,j,(b-j)//2))
    return out
def ideal(E,mod=None):
    vals=[1**i*2**j*3**l for (i,j,l) in reps(E)]
    if mod: vals=[v%mod for v in vals]+[mod]
    g=reduce(gcd,vals,0)
    return g
print("Over Z (generator of R_E; 0 = zero ideal):")
for b in (4,3,2,1,0):
    print(b,[ideal((a,b)) for a in range(5)])
print("Over Z/18: generator gcd(.,18):")
for E in [(0,2),(0,4),(1,1),(2,2),(1,3),(1,5),(3,7),(2,6)]:
    print(E, ideal(E,18), "zero ideal" if ideal(E,18)==18 else "")
