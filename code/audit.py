"""Independent deterministic tests of the exponent and the tilted error scale.

Evaluate the four branches explicitly under the original measure. No price,
normal CDF, simulation or pricing function from verify.py is used.
"""
from decimal import Decimal as D, localcontext
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)

def ell(x):
    return ((x.exp()+(-x).exp())/2).ln()

def test(L,beta_sign):
    g=k=D('0.4')
    q=1/D(L)**2
    h=beta_sign*g/L
    n=D(L)**6/64
    sqn=n.sqrt()
    a1,a2=(g+h)/(2*sqn),(g-h)/(2*sqn)
    w2=(1-q)*h*h+q*g*g
    t0=k/w2+D('0.5')
    branches=[]
    for i in (-1,1):
        for j in (-1,1):
            x=i*a1-ell(a1)
            y=j*a2-ell(a2)
            base=((1-q) if i==j else q)/2
            branches.append((base*y.exp(),x-y))
    def moments(t):
        terms=[(prob*(t*x).exp(),x) for prob,x in branches]
        mass=sum(b for b,x in terms)
        mean=sum(b*x for b,x in terms)/mass
        v=sum(b*(x-mean)**2 for b,x in terms)/mass
        m3=sum(b*abs(x-mean)**3 for b,x in terms)/mass
        k4=sum(b*(x-mean)**4 for b,x in terms)/mass-3*v*v
        return n*mass.ln(),n*mean,n*v,n*m3,n*k4
    K0,_,s0,_,d4=moments(D(0))
    K1=moments(D(1))[0]
    assert max(abs(K0),abs(K1))<D('1e-65')
    t=t0
    for it in range(30):
        K,m,v,m3,_=moments(t)
        if abs(m-k)<D('1e-65'):
            break
        t+=(k-m)/v
    assert abs(m-k)<D('1e-65') and t>1
    base=w2*(t0*t0-t0)/2
    correction=moments(t0)[0]-base
    diff=(K-t*k)-(base-t0*k)
    expected=D(64)/(24*(1+beta_sign**2)**4)
    # The Berry--Esseen constant is omitted from this dimensionless diagnostic.
    return dict(L=L,sign=beta_sign,n=n,q=q,h=h,log_mgf_at_0=K0,log_mgf_at_1=K1,
                abs_saddle_residual=abs(m-k),fourth_cumulant_relative=d4*n/(q*g**4),
                variance_at_zero_over_w2=s0/w2,t_over_t0=t/t0,s_over_w=(v/w2).sqrt(),
                berry_scale=t*m3/v,K_correction=correction,saddle_exponent_diff=diff,
                expected_exponent=expected,movement_cost=correction-diff)

def main():
    with localcontext() as ctx:
        ctx.prec=95
        rows=[test(L,s) for L in [4,8,16,32,64,128,256,512,1024,2048,4096] for s in [-1,0,1]]
        for r in rows:
            assert r['movement_cost']>=-D('1e-60')
            if r['L']==4096:
                assert abs(r['saddle_exponent_diff']/r['expected_exponent']-1)<D('0.0001')
                assert r['berry_scale']<D('0.003')
                assert abs(r['fourth_cumulant_relative']-1)<D('0.0001')
        with (OUT/'saddle_audit.csv').open('w',encoding='utf8',newline='') as f:
            fp=csv.DictWriter(f,fieldnames=rows[0].keys())
            fp.writeheader()
            for r in rows:
                fp.writerow({k:format(v,'.15g') if isinstance(v,D) else v for k,v in r.items()})
        print('Passed',len(rows),'four-branch transform checks')
        for r in rows[-3:]:
            print(r['sign'],*[float(r[k]) for k in ['saddle_exponent_diff','expected_exponent','berry_scale']])
if __name__=='__main__':
    main()
