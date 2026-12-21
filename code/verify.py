"""Reproduce the tables and stress tests for Exchange Options near Perfect Correlation.
The computations use no prior paper code, network, option library or fitted prices.
Run from any directory with Python 3.10+, NumPy and Matplotlib.
"""
from pathlib import Path
from decimal import Decimal as D, localcontext
from functools import lru_cache
import math as mt
import csv
import hashlib
import itertools
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)
G = 0.4

def write(name, rows):
    with (OUT / (name+'.csv')).open('w', encoding='utf-8', newline='') as fp:
        w = csv.DictWriter(fp, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

@lru_cache(None)
def sqrt2pi(digits):
    # Arithmetic-geometric mean, with guard digits
    with localcontext() as ctx:
        ctx.prec = digits+12
        a, b, t, f = D(1), D('0.5').sqrt(), D('0.25'), D(1)
        for _ in range(12):
            x, b = (a+b)/2, (a*b).sqrt()
            t -= f*(x-a)**2
            a, f = x, 2*f
        return ((a+b)**2/(2*t)).sqrt()

def norm_tail(x, digits):
    # Phi(-x). For x >= 18 the Mills series is stopped well before divergence.
    # For smaller x use the convergent positive series for exp(x^2/2)*(Phi(x)-1/2).
    density = (-x*x/2).exp()/sqrt2pi(digits)
    if x >= 18:
        term = tot = 1/x
        for j in range(1,118):
            term *= -(2*j-1)/(x*x)
            tot += term
        return density*tot
    term = tot = x
    j = 0
    while True:
        j += 1
        term *= x*x/(2*j+1)
        old = tot
        tot += term
        if old == tot:
            break
    return D('0.5') - density*tot

def black(k,w,digits=160):
    with localcontext() as ctx:
        ctx.prec = digits
        k, w = D(str(k)), D(str(w))
        return norm_tail(k/w-w/2,digits) - k.exp()*norm_tail(k/w+w/2,digits)

def lazy(n,q,k,g=G,digits=56):
    """Equal v. Reverse Laurent-coefficient recursion, unscaled until final division."""
    with localcontext() as ctx:
        ctx.prec, ctx.Emax, ctx.Emin = digits, 999999999, -999999999
        q, k, g = map(lambda x: D(str(x)), (q,k,g))
        b = g/D(n).sqrt()
        R = b.exp()
        up, down, flat = q/(1+R), q*R/(1+R), 1-q
        ek = k.exp()
        higher, now = D(0), D(1)
        gross = (n*b).exp()
        mass = call = D(0)
        for j in range(n,0,-1):
            mass += (1+gross)*now
            if b*j > k:
                call += (gross-ek)*now
            lower = ((n+j+1)*down*higher + j*flat*now) / ((n-j+1)*up)
            gross /= R
            higher, now = now, lower
        return call/(mass+now)

def logrot(n,w,k):
    # Equal volatilities, b1=-b2=w/2, with an independent common factor.
    d = w / mt.sqrt(n)
    p = 1/(1+mt.exp(-d))   # under P1
    j = np.arange(n)
    logs = np.r_[0., np.cumsum(np.log((n-j)/(j+1))+d)]
    x = (2*np.arange(n+1)-n)*d-k
    use = x>0
    if not np.any(use):
        return -mt.inf
    assert abs(p-0.5-0.5*mt.tanh(d/2))<1e-14
    return float(np.logaddexp.reduce(logs[use]+np.log(-np.expm1(-x[use]))) -
                 np.logaddexp.reduce(logs))

def lcosh(x):
    return mt.log1p(2*mt.sinh(x/2)**2)

def binpmf(n,p):
    """Mode-centred adjacent probability ratios, no factorials."""
    if n==0 or p==0:
        return np.r_[1.,np.zeros(n)]
    if p==1:
        return np.r_[np.zeros(n),1.]
    i = min(int((n+1)*p),n)
    a = np.empty(n+1)
    a[i] = 1
    j = np.arange(i,0,-1,dtype=float)
    a[:i] = np.cumprod((j/(n+1-j))*((1-p)/p))[::-1]
    j = np.arange(i,n,dtype=float)
    a[i+1:] = np.cumprod(((n-j)/(j+1))*(p/(1-p)))
    return a/a.sum()

def conditional(n,q,g,h,ks,cut=1e-55):
    """P1. Use only nonnegative contributions, including the survival-payoff recursion.
    Terms with total probability <= cut are dropped. Returns a floating-point check
    of the mass omitted. Works for either sign of h and incommensurable jumps.
    """
    ks = np.atleast_1d(ks).astype(float)
    a1,a2 = (g+h)/(2*mt.sqrt(n)), (g-h)/(2*mt.sqrt(n))
    c = n*(lcosh(a1)-lcosh(a2))
    u = (1+mt.tanh(a1))/2
    ucommon = u if h>=0 else 1-u
    d = abs(h)/mt.sqrt(n)
    b = 2*d
    out = np.zeros(len(ks))
    pm = binpmf(n,q)
    mask = pm>cut/(n+1)
    for m in np.flatnonzero(mask):
        N = n-m
        shift = (2*np.arange(m+1)-m)*g/mt.sqrt(n) - c
        pj = binpmf(m,u)
        if d==0:
            val = -np.expm1(-np.maximum(shift[None,:]-ks[:,None],0))
        else:
            ps = binpmf(N,ucommon)
            # F[i]=P(S>=i), D[i]=E[(1-exp(-b(S-i)))^+] for common up-count S.
            F = np.r_[np.cumsum(ps[::-1])[::-1],0.]
            fac = np.exp(-b*np.arange(N+1))
            assert fac[-1]>1e-240
            Dv = np.r_[-mt.expm1(-b) * np.cumsum((F[1:]*fac)[::-1])[::-1]/fac,0.]
            strike = ks[:,None]-shift[None,:]
            i = np.clip(np.floor((strike+d*N)/b)+1,0,N+1).astype(int)
            dx = np.maximum((2*i-N)*d-strike,0)
            val = -np.expm1(-dx)*F[i]+np.exp(-dx)*Dv[i]
        out += pm[m]*(val@pj)
    return out,float(pm[~mask].sum())

def brute(n,q,g,h,k):
    # Direct enumeration under the original measure
    a1,a2 = (g+h)/(2*mt.sqrt(n)),(g-h)/(2*mt.sqrt(n))
    branches = [(s,t,((1-q) if s==t else q)/2) for s in (-1,1) for t in (-1,1)]
    def contribution(path):
        x,y,p = zip(*path)
        x1 = mt.exp(a1*sum(x)-n*lcosh(a1))
        x2 = mt.exp(k+a2*sum(y)-n*lcosh(a2))
        return mt.prod(p)*max(x1-x2,0)
    return mt.fsum(contribution(path) for path in itertools.product(branches,repeat=n))

def cross_checks():
    errs = []
    for n,q,h,k in itertools.product([2,4,6],[0.,.0001,.25,.5],[0.,-.13,.071],[-.05,0.,.13]):
        direct = brute(n,q,G,h,k)
        pos = conditional(n,q,G,h,[k],0)[0][0]
        errs.append(abs(pos-direct))
    rel = []
    for n,q,k in itertools.product([33,81,256,777],[0.001,0.05,0.25],[0.,.1,.4]):
        fast = conditional(n,q,G,0,[k],1e-100)[0][0]
        dec = float(lazy(n,q,k))
        rel.append(abs(fast/dec-1))
    prec = []
    for n,q in [(65536,0.0078125),(32768,1/32768),(65537,0.009)]:
        a = lazy(n,q,G)
        b = lazy(n,q,G,digits=88)
        prec.append(float(abs(a-b)/b))
    gauss = []
    for z in [.1,1,4,8,13,17.99,18.01,30,100,256]:
        p = black(G,G/z)
        u = black(G,G/z,210)
        gauss.append(float(abs(p-u)/p))
    assert max(errs)<1e-13 and max(rel)<1e-10 and max(prec)<1e-42 and max(gauss)<1e-50
    return dict(direct_cases=len(errs), direct_max_abs=max(errs), lazy_cases=len(rel),
                lazy_max_relative=max(rel), precision_max_relative=max(prec),
                gaussian_repeated_precision_max_relative=max(gauss))

def at_money(mu,z):
    # Skellam mixture evaluated by two independent Poisson sums.
    a = [mt.exp(-mu/2)]
    for i in range(1,32):
        a.append(a[-1]*mu/(2*i))
    den = mt.exp(-z*z/2)/mt.sqrt(2*mt.pi) - z*.5*mt.erfc(z/mt.sqrt(2))
    v = mt.fsum(x*y*max((i-j)/mt.sqrt(mu)-z,0) for i,x in enumerate(a)
                for j,y in enumerate(a))
    return v/den

def local():
    lo,hi = 0.,1.
    for _ in range(60):
        m = (lo+hi)/2
        if at_money(.5,m)<1:
            lo = m
        else:
            hi = m
    root = (lo+hi)/2
    rows=[]
    for z in [0.,.4,.5,root,.6,1.,1.4]:
        for n in [64,256,1024,4096,16384]:
            q = .5/n
            w = G*mt.sqrt(q)
            ratio = float(lazy(n,q,z*w)/black(z*w,w))
            rows.append(dict(z=z,n=n,ratio=ratio,limit=at_money(.5,z)))
    write('local',rows)
    return root

def wings():
    rows = []
    for name in ['inside','edge','outside','finite_r','small_r']:
        for n in [256,1024,4096,16384,65536,262144]:
            q = dict(inside=n**(-.25),edge=(.125/n)**(1/3),outside=n**(-.4),
                     finite_r=.25/mt.sqrt(n),small_r=1/n)[name]
            w = G*mt.sqrt(q)
            c = lazy(n,q,G)
            b = black(G,w)
            rr = float((c/b).ln())
            lr = logrot(n,w,G)-float(b.ln())
            rows.append(dict(case=name,n=n,q=q,nq=n*q,nq3=n*q**3,r=mt.sqrt(n)*q/G,
                         log_tree=float(c.ln()),log_black=float(b.ln()),log_ratio=rr,
                         ratio_per_B=rr*q/G**2,log_rot_ratio=lr,quartic=1/(24*n*q**3)))
    write('tails',rows)
    rows=[]
    for n in (4096,65536,262144):
        q=(.125/n)**(1/3)
        for shift in (0,.25,.5,.75):
            k=G*(1+shift/mt.sqrt(n))
            v=lazy(n,q,k)
            rows.append(dict(n=n,phase=shift,k=k,ratio=float(v/black(k,G*mt.sqrt(q))),
                             predicted=mt.exp((k/G)**4/3)))
    write('phase',rows)

def unequal():
    # Irrational absolute ratio h/g at these q. Pair both signs.
    rows=[]
    for n in [257,1021,4093,16381,32749]:
        q=(1/(192*n))**(1/3)
        for sign in (-1,1):
            h=sign*G*mt.sqrt(q)
            w=mt.sqrt((1-q)*h*h+q*G*G)
            k=G
            v,skip=conditional(n,q,G,h,[k],1.e-65)
            b=float(black(k,w))
            assert b>1.e-44
            rows.append(dict(n=n,q=q,h=h,k=k,w=w,tree=v[0],benchmark=b,
                             ratio=v[0]/b,limit=mt.exp(.5),omitted_mass=skip))
    write('unequal',rows)

def one_jump():
    rows=[]
    for n in [256,4096,65536,262144]:
        w=G/n
        for target in [.5,1.,2.]:
            lo,hi=0.,12*w
            for _ in range(62):
                m=(lo+hi)/2
                if float(black(m,w))>G/(2*target*n**1.5):
                    lo=m
                else:
                    hi=m
            k=(lo+hi)/2
            rows.append(dict(n=n,target=target,k=k,z=k/w,step=k*mt.sqrt(n),
                    Lambda=k**4*n**5,ratio=float(lazy(n,1/n**2,k)/black(k,w))))
    write('one_jump',rows)

def fx():
    rows=[]
    hashes={'ecb':'734503e8210fc4b152bccd7085f0c681ac0db25545136f364a571f964a0388ae',
            'h10':'1fa449807e4af3ffacdca4d361fe5139b95a1ac2b4f511975813bf0704bfe3f7'}
    checks={}
    for src in ['ecb','h10']:
        f=ROOT/'data'/(src+'.csv')
        assert hashlib.sha256(f.read_bytes()).hexdigest()==hashes[src]
        with f.open(encoding='utf-8-sig') as fp:
            raw=list(csv.reader(fp))[1:]
        ts=[r[0] for r in raw]
        assert ts==sorted(set(ts)) and ts[0]=='2009-12-31' and ts[-1]=='2025-12-31'
        assert all(all(r[1:]) or not any(r[1:]) for r in raw)
        mat=[r for r in raw if all(r)]
        year=np.array([int(r[0][:4]) for r in mat[1:]])
        fxp=np.array([r[1:] for r in mat],float)
        assert (fxp>0).all() and np.isfinite(fxp).all()
        if src=='h10':
            fxp[:,1]*=fxp[:,0]
        ret=-np.diff(np.log(fxp),axis=0)
        checks[src]=dict(raw=len(raw),complete=len(mat),returns=len(ret),sha256=hashes[src])
        for y in range(2010,2026):
            a=ret[year==y]
            for j in range(1,a.shape[1]):
                x=a[:,[0,j]]
                sample=src.upper()+('_HKD' if j==1 else '_GBP')
                cov=np.cov(x,rowvar=False)*252
                v1,v2=np.sqrt(np.diag(cov))
                rho=cov[0,1]/(v1*v2)
                q,g,h=(1-rho)/2,v1+v2,v1-v2
                w=mt.sqrt((1-q)*h*h+q*g*g)
                assert abs(w-np.std(x[:,0]-x[:,1],ddof=1)*mt.sqrt(252))<1e-13
                ks=[0,w,.005,.01]
                bs=[float(black(k,w)) for k in ks]
                for n in [64,256,1024]:
                    prices,skip=conditional(n,q,g,h,ks,1e-75)
                    for k,tag,b,v in zip(ks,['ATM','one_sd','50_log_bp','100_log_bp'],bs,prices):
                        rows.append(dict(sample=sample,year=y,obs=len(x),v1=v1,v2=v2,
                                rho=rho,q=q,w=w,eta=q*g*g/w**2,n=n,nu=n*q,label=tag,
                                k=k,z=k/w,tree=v,benchmark=b,ratio=v/b,
                                abs_error_bp=1e4*abs(v-b),signed_error_bp=1e4*(v-b),
                                omitted_mass=skip))
    write('fx_prices',rows)
    summaries=[]
    for sample,n,tag in itertools.product(['ECB_HKD','H10_HKD','ECB_GBP'],
                           [64,256,1024],['ATM','one_sd','50_log_bp','100_log_bp']):
        subset=[r for r in rows if r['sample']==sample and r['n']==n and r['label']==tag]
        assert len(subset)==16
        def stats(col):
            return np.array([r[col] for r in subset])
        summaries.append(dict(sample=sample,n=n,label=tag,med_rho=np.median(stats('rho')),
                   med_nu=np.median(stats('nu')),med_eta=np.median(stats('eta')),
                   med_z=np.median(stats('z')),med_ratio=np.median(stats('ratio')),
                   med_abs_bp=np.median(stats('abs_error_bp')),
                   min_ratio=min(stats('ratio')),max_ratio=max(stats('ratio')),
                   years_above=int((stats('ratio')>1).sum())))
    write('fx_summary',summaries)
    checks['min_fx_benchmark']=min(r['benchmark'] for r in rows)
    checks['max_fx_omitted_mass']=max(r['omitted_mass'] for r in rows)
    return checks

def explicit_jump():
    """No solving for the strike. Exact one-event contribution and a union bound.
    At q=n^-2 and h=0 the neglected upper bound in normalized price is
    g E[M 1(M>=2)]/sqrt(n) <= g/(n^2 sqrt(n)).
    """
    rows=[]
    with localcontext() as ctx:
        ctx.prec=225
        g=D('0.4')
        for power in [6,12,24,48,96]:
            n=D(10)**power
            t=n.ln()
            w=g/n
            for target in [D('.5'),D(1),D(2)]:
                offset=(4*target**2/sqrt2pi(225)**2).ln()
                z=(t-2*t.ln()+offset).sqrt()
                k=w*z
                b=g/n.sqrt()
                ref=black(k,w,210)
                p1=(1-1/n**2)**(n-1)/n
                # Conditional probability of positive rare sign under P1
                part=p1*(1-(k-b).exp())/(1+(-b).exp())
                gap=g/(n**2*n.sqrt())
                rows.append(dict(log10_n=power,target=target,z=float(z),
                    scaled_strike=float(k*n.sqrt()),one_jump_ratio=float(part/ref),
                    max_missing_ratio=float(gap/ref),
                    D=float(z*z+4*z.ln()-t+(sqrt2pi(225)**2/4).ln())))
    write('explicit_jump',rows)

def main():
    explicit_jump()
    checks=cross_checks()
    checks['crossing']=local()
    print('Internal comparisons',checks,flush=True)
    checks.update(fx())
    print('Historical calibrations complete',flush=True)
    unequal()
    print('Unequal volatilities complete',flush=True)
    one_jump()
    wings()
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf8')
    print('All checks complete',flush=True)

if __name__=='__main__':
    main()
