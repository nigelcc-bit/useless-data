"""Validation of the maths behind T6-T9 (run: python check_math.py).

1) Variance-ratio z (homoskedastic and Lo-MacKinlay robust) has ~5% size on fat-tailed random walks
2) RLS with lambda=1 converges to batch OLS (T7 HAR fitter)
3) Online logit Brier skill vs expanding base rate is <= 0 on pure noise (T9 scoring is honest)
4) Abramowitz-Stegun 26.2.17 normal CDF error (T8 p-values)
"""
import numpy as np
rng=np.random.default_rng(1)

# 1) Variance ratio z on random walk: robust & homoskedastic z should be ~N(0,1) across independent windows
def vr_stats(r,q):
    N=len(r); mu=r.mean()
    rq=np.array([r[i-q+1:i+1].sum() for i in range(q-1,N)])
    vr=rq.var()/(q*r.var())
    se=np.sqrt(2*(2*q-1)*(q-1)/(3*q*N))
    d2=(r-mu)**2; den=d2.sum(); th=0
    for j in range(1,q):
        dj=N*(d2[j:]*d2[:-j]).sum()/den**2
        th+=(2*(q-j)/q)**2*dj
    return (vr-1)/se, (vr-1)*np.sqrt(N)/np.sqrt(th)
zs=np.array([vr_stats(rng.standard_t(4,252)*0.01,5) for _ in range(3000)])
print("VR z homo sd %.2f mean %.2f | robust sd %.2f mean %.2f"%(zs[:,0].std(),zs[:,0].mean(),zs[:,1].std(),zs[:,1].mean()))
print("reject rate |z|>1.96 homo %.3f robust %.3f"%((abs(zs[:,0])>1.96).mean(),(abs(zs[:,1])>1.96).mean()))

# 2) RLS with lam=1 should converge to batch OLS
n=3000; X=np.c_[np.ones(n),rng.normal(size=(n,3))]; beta=np.array([0.5,0.4,0.3,0.2])
y=X@beta+rng.normal(0,0.5,n)
th=np.zeros(4); P=np.eye(4)*100
for t in range(n):
    x=X[t]; Px=P@x; den=1+x@Px; e=y[t]-x@th
    th=th+Px/den*e; P=(P-np.outer(Px,Px)/den)/1
print("RLS ",np.round(th,4)); print("OLS ",np.round(np.linalg.lstsq(X,y,rcond=None)[0],4))

# 3) Online logit on pure noise: Brier skill vs expanding base rate should be <= ~0
K=8; w=np.zeros(K); h=10; n=6000
Xf=np.clip(rng.normal(size=(n,7)),-4,4); yv=(rng.random(n)<0.55).astype(float)
p=np.zeros(n); bsM=bsB=0; sy=ny=0
for t in range(n):
    x=np.r_[1,Xf[t]]; p[t]=1/(1+np.exp(-x@w))
    s=t-h-1
    if s>=0:
        lab=yv[s]
        pb=sy/ny if ny else 0.5
        if t>250: bsM+=(p[s]-lab)**2; bsB+=(pb-lab)**2
        xo=np.r_[1,Xf[s]]; g=lab-1/(1+np.exp(-xo@w))
        reg=0.001*w; reg[0]=0; w+=0.02*(g*xo-reg); sy+=lab; ny+=1
print("noise BSS %.4f (expect <=0)"%(1-bsM/bsB))

# 4) normal cdf approximation (A&S 26.2.17)
from math import erf,sqrt,exp
def ncdf(x):
    ax=abs(x); t=1/(1+0.2316419*ax); d=0.3989422804*exp(-ax*ax/2)
    pp=d*t*(0.319381530+t*(-0.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))))
    return 1-pp if x>=0 else pp
print("max cdf err",max(abs(ncdf(x)-0.5*(1+erf(x/sqrt(2)))) for x in np.linspace(-5,5,1001)))
