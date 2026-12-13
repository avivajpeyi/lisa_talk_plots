"""Check the plotted means and determinant/trace equivalence with unequal counts."""
import numpy as np
from .artwork import BLOCKS,FINE,GROUPS,X,Y

def check():
    for g in GROUPS:
        assert np.isclose(BLOCKS[:,g].mean(),FINE[g].mean())
        assert np.isclose(Y[g].mean(),485-23*BLOCKS[:,g].mean())
        assert all(X[g]!=X[g].mean())
    rng=np.random.default_rng(13)
    original=factored=0.
    duration=37.
    for count in (3,7,9):
        z=rng.normal(size=(count,3))+1j*rng.normal(size=(count,3))
        summed=z.T@z.conj()
        T=np.eye(3)+np.tril(rng.normal(size=(3,3))+1j*rng.normal(size=(3,3)),-1)
        D=np.diag(np.exp(rng.normal(size=3)))
        precision=T.conj().T@np.linalg.inv(D)@T
        S=np.linalg.inv(precision)
        mean=summed/(count*duration)
        a=count*np.linalg.slogdet(S)[1]+(np.trace(np.linalg.solve(S,summed))/duration).real
        b=count*(np.linalg.slogdet(D)[1]+np.trace(precision@mean).real)
        assert np.isclose(a,b,rtol=1e-12,atol=1e-12)
        original-=a
        factored-=b
    print(f"Core log likelihood difference: {abs(original-factored):.3g}; all six plotted bin means verified.")

if __name__=="__main__":
    check()

