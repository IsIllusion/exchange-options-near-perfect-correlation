"""Check the nine printed tables, selected prose figures and source completeness."""
from pathlib import Path
import csv
import math
import json
from statistics import median
import re
root=Path(__file__).resolve().parents[1]
tex=(root/'paper.tex').read_text(encoding='utf-8')
def rows(name):
    with (root/'results'/(name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
def tab(label):
    area=tex.split(r'\label{tab:'+label+'}')[1].split(r'\end{tabular*}')[0]
    body=area.split(r'\midrule')[1].split(r'\bottomrule')[0]
    return [[x.strip().replace(' ','') for x in l.strip().rstrip('\\').split('&')]
            for l in body.splitlines() if '&' in l]
tails=rows('tails')
assert len(tails)==30
for i,case in enumerate(['inside','edge','outside','finite_r','small_r']):
    data=[r for r in tails if r['case']==case and int(r['n']) in [1024,16384,262144]]
    actual=[format(float(r['log_ratio' if i<3 else 'ratio_per_B']),'.5f') for r in data]
    assert tab('tails')[i][2:5]==actual,(case,actual)
    if case=='small_r':
        assert all(r['log_rot_ratio']=='-inf' for r in data)
target=.5/.4**2-(.625/.4*math.asinh(4)-.625**2*(math.sqrt(17)-1))
assert tab('tails')[3][-1]==format(target,'.5f')
assert tab('tails')[1][-1]==format(1/3,'.5f')
uneq=rows('unequal')
for i,n in enumerate([257,1021,4093,16381,32749]):
    data=[r for r in uneq if int(r['n'])==n]
    mant,power=format(float(data[0]['benchmark']),'.3e').split('e')
    latex=r'\('+mant+r'\times10^{'+str(int(power))+r'}\)'
    cells=[format(n,','),latex]+[format(float(r['ratio']),'.5f') for r in data]
    assert tab('uneq')[i]==cells,(tab('uneq')[i],cells)
assert format(math.exp(.5),'.5f') in tex
fx=rows('fx_summary')
def rounded(x,places):
    y=format(float(x),'.'+str(places)+'f')
    return y[1:] if y.startswith('0.') else y
for i,name in enumerate(['ECB_HKD','H10_HKD','ECB_GBP']):
    data=[r for r in fx if r['sample']==name and int(r['n'])==256]
    nums=[rounded(data[0]['med_rho'],5),rounded(data[0]['med_nu'],3)]
    for label in ('ATM','one_sd','100_log_bp'):
        r=next(r for r in data if r['label']==label)
        nums.extend([rounded(r['med_ratio'],4),rounded(r['med_abs_bp'],3)])
        if i<2 and label!='one_sd':
            assert int(r['years_above'])==(0 if label=='ATM' else 14)
    assert tab('fx')[i][1:]==nums,(tab('fx')[i],nums)
assert len(rows('fx_prices'))==576
assert len(rows('saddle_audit'))==33
assert len(rows('search_queries'))==75 and len(rows('source_lookups'))==57
meta=json.loads((root/'results/checks.json').read_text())
assert meta['direct_cases']==108 and meta['lazy_cases']==36
assert meta['ecb']['returns']==4097 and meta['h10']['returns']==4001
for r in rows('one_jump'):
    if int(r['n'])==262144:
        assert format(float(r['ratio']),'.5f') in tex
for r in rows('explicit_jump'):
    if float(r['target'])==1 and int(r['log10_n']) in (6,24,96):
        assert format(float(r['one_jump_ratio']),'.5f') in tex
atg = rows("atg_summary")
assert len(atg)==3 and len(rows("atg_fx"))==144
for i, r in enumerate(atg):
    nums = [format(float(r[k]), spec) for k, spec in [
        ("S_half", ".3f"), ("first_cut_rank_10pct", ",.1f"),
        ("k1_lower_10pct", ",.0f"), ("lift_relative_error", ".4f"),
        ("swap_relative_error", ".4f"), ("monitor_ratio", ".2f"), ("monitor_gap_bp", ".2f")]]
    assert tab("atg")[i][1:] == nums, (tab("atg")[i], nums)
assert len(rows("atg_monitor")) == 48
small = rows("atg_small")
assert len(small)==55 and all(r["terminal_integer_match"]=="True" for r in small)
assert max(float(r["max_basis_error"]) for r in small) < 2e-13
assert max(float(r["max_price_gap"]) for r in small) < 5e-15
cases = rows("repair_small")
assert {(int(r["n"]), float(r["q"]), int(r["d"])) for r in cases} == {
    (n, q, d) for n in range(2, 14) for q in (0., 1/256, 1/16, 1/4, 1/2)
    for d in range(1, n//2+2)}
assert len(cases) == 270
for r in cases:
    n, q, d = int(r["n"]), float(r["q"]), int(r["d"])
    mul = 1 + n%2
    assert int(r["rank_u"]) <= mul*d*d and int(r["rank_v"]) <= mul*2
    assert float(r["kappa"]) <= 1+2e-13 and float(r["terminal_gap"]) < 2e-16
    loss, even = float(r["loss"]), float(r["even_loss"])
    if n%2:
        assert loss <= math.hypot(1, 1-2*q)*even + 2e-13
    else:
        assert abs(loss-even) < 2e-13
fixed = rows("repair_fx")
def key(r):
    return r["sample"], r["year"], r["n"], r["label"]
trees = {key(r): r for r in rows("fx_prices") if r["n"] == "256"}
assert len(fixed) == len(trees) == 192 and set(map(key, fixed)) == set(trees)
assert sum(float(r["low_price"]) < 0 for r in fixed) == 8
assert max(float(r["price_gap"]) for r in fixed) < 4e-16
for r in fixed:
    orig = trees[key(r)]
    assert all(float(r[k]) == float(orig[k]) for k in ("k", "q", "benchmark"))
    assert abs(float(r["tree"])-float(orig["tree"])) < 1e-13
    assert abs(float(r["repaired_price"])-float(r["tree"])) == float(r["price_gap"])
    for col, ratio in (("tree","tree_ratio"),("low_price","low_ratio"),("repaired_price","repair_ratio")):
        assert float(r[col]) / float(r["benchmark"]) == float(r[ratio])
    a, d, x = int(r["n"])//2, int(r["d"]), (1-2*float(r["q"]))**2
    assert 1 <= d <= a+1 and int(r["width"]) == max(2, d*d)
    # Independent geometric sums include the diagonal modes fixed by the swap.
    def spectral_loss(t):
        full = sum(x**i for i in range(a+1))**2
        tail = full - sum(x**i for i in range(t))**2
        diag = sum(x**(2*i) for i in range(t, a+1))
        return tail/full, 2*(tail-diag)/full
    low, corr = spectral_loss(d)
    assert abs(low-float(r["low_loss"])**2) < 1e-13
    assert abs(corr-float(r["repair_loss"])**2) < 1e-13
    assert corr <= float(r["delta"])**2 == .25**2
    assert d == 1 or .25**2 < spectral_loss(d-1)[1]
for i, sample in enumerate(("ECB_HKD", "H10_HKD", "ECB_GBP")):
    chosen = [r for r in fixed if r["sample"] == sample and r["label"] == "100_log_bp"]
    assert len(chosen) == 16
    cols = ("d","width","low_loss","repair_loss","tree_ratio","low_ratio","repair_ratio")
    items = [format(median(float(r[k]) for r in chosen), spec)
             for k,spec in zip(cols, [".1f",",.1f"]+[".4f"]*5)]
    assert tab("repair")[i][1:] == items, (tab("repair")[i], items)
stress = next(r for r in fixed if key(r)==("ECB_HKD","2015","256","100_log_bp"))
assert format(float(stress["low_price"]), ".4e") == "-6.9251e-05"
assert format(float(stress["repaired_price"]), ".4e") == "5.6349e-05"
shifts = rows('weighted_shifts')
assert len(shifts) == 12 and sum(int(r["shifts"]) for r in shifts) == 480
assert all(float(r["best_kappa"]) <= float(r["flat_kappa"])+1e-12 for r in shifts)
for i,(a,b,rho) in enumerate([(2,3,.5),(3,3,.875),(5,7,.5),(7,7,.5)]):
    r = next(r for r in shifts if (int(r["a"]), int(r["b"]), float(r["rho"])) == (a,b,rho))
    cells = [str(a), str(b), format(rho, ".3f")]
    cells += [format(float(r[k]),".4f") for k in ("flat_kappa","unshifted_kappa","best_kappa")]
    cells += [r["best_rank_1"], r["best_rank_2"]]
    assert tab("weights")[i] == cells
# Midpoint results. Reconstruct cuts and bounds from basic inputs only.
strips = rows('strip_small')
assert len(strips)==498
assert {(int(r["n"]),float(r["q"]),int(r["d"]),int(r["D"])) for r in strips} == {
    (n,q,d,D) for n in range(2,14) for q in (1/256,1/16,1/4)
    for d in range(1,n//2+2) for D in range(d,n//2+2)}
for r in strips:
    n, d, D = (int(r[k]) for k in ('n','d','D'))
    x = (1-2*float(r['q']))**2
    unit = range(n//2+1)
    omitted = sum(x**(i+j) for i in unit for j in unit
                  if i != j and max(i,j)>=d and not (j==0 and i<D))
    loss2 = 2*omitted / sum(x**i for i in unit)**2
    assert abs(float(r["even_loss"])**2-loss2) < 1e-13
    if n%2:
        assert float(r["loss"])**2 <= (1+x)*loss2 + 1e-12
    else:
        assert abs(float(r["loss"])**2-loss2) < 1e-12
    assert int(r["rank_u"]) <= (1+n%2)*(d*d+D-d)
    assert int(r["rank_v"]) <= (1+n%2)*(2+(d<D))
    assert float(r["kappa"]) <= 1+2e-13
    assert max(float(r[k]) for k in ('early_gap','terminal_gap')) < 3e-16

paths = rows('midpoint_path')
assert len(paths)==15
for row in paths:
    d, D, n = (int(row[k]) for k in ('d','D','n'))
    delta, q, bias, strip = (float(row[k]) for k in ('delta','q','bias','strip_bias'))
    lam, t = -math.log1p(-2*q), math.log(2/delta)
    limit = math.exp(-t)/math.sqrt(math.pi*t)-math.erfc(math.sqrt(t))
    assert abs(float(row['limit'])-limit) < 2e-15
    assert q == n**(-.25) and d == math.ceil(2*t/(4*q*(1-q)))
    assert D == max(d, math.ceil(2*math.log(1/q)/lam))
    assert 0 <= strip <= bias <= 1/math.expm1(lam*d)
    assert strip <= 1/math.expm1(lam*D)
    assert abs(float(row['strip_cap'])-1/math.expm1(lam*D)) < 1e-14
    assert abs(float(row['gaussian'])-math.erf(.1*math.sqrt(q))) < 1e-15
primary = [r for r in paths if float(r['delta'])==.25]
assert len(tab("mid")) == len(primary) == 5
for i,r in enumerate(primary):
    tree = abs(float(r["tree"])/float(r["gaussian"])-1)
    values = (tree, float(r['bias']), float(r['strip_bias']))
    assert tab("mid")[i] == [format(int(r["n"]),","),r["d"],r["D"]]+[
        format(100*x,".6f") for x in values]
assert format(100*float(primary[0]['limit']),".6f") in tex

midfx, stressmid = rows("midpoint_fx"), rows("midpoint_unequal")
assert len(midfx)==240 and len(stressmid)==200
original = {(r['sample'], r['year']): r for r in rows("atg_monitor")}
basecut = {(r['sample'],r['year']):r['d'] for r in fixed}
assert {(r['sample'],r['year'],float(r['z'])) for r in midfx} == {
    (s,y,z) for s,y in original for z in (-1,-.5,0,.5,1)}
for row in midfx+stressmid:
    n, d, D = (int(row[k]) for k in ('n','d','D'))
    q, v, u, z, k, tol = (float(row[key]) for key in ('q','v1','v2','z','k','tol'))
    a = n//2
    w = math.sqrt(a/n*(v*v+u*u-2*(1-2*q)*v*u))
    assert abs(w*z-k)<1e-14 and tol==.0001
    def call(z):
        return (math.erfc((z-w/2)/math.sqrt(2))-
                math.exp(z*w)*math.erfc((z+w/2)/math.sqrt(2)))/2
    bench = float(row['benchmark'])
    assert 0 < bench and abs(bench-call(z)) < 1e-14
    scale = math.sqrt(v*u*q*a/n)*math.exp(a*(u*u+v*v)/(4*n))
    req = math.log1p(math.exp(w/2)*scale/(tol*call(1)))/(-math.log1p(-2*q))
    assert D==min(a+1,max(d,math.ceil(req)))
    cap = 0 if D>a else math.exp(k/2)*scale/bench/math.expm1(-D*math.log1p(-2*q))
    assert abs(cap-float(row["certificate"]))<1e-13 and cap <= tol
    for col, ref in (('base','tree'),('strip','tree'),('tree','benchmark')):
        gap = abs(float(row[col])-float(row[ref]))/bench
        assert gap == float(row[col+'_error'])
    assert abs(float(row['strip'])-float(row['tree'])) <= bench*cap+2e-14
    if row['sample']!="synthetic":
        ind = (row['sample'],row['year'])
        assert all(row[k]==original[ind][k] for k in ("q","v1","v2","n"))
        assert row["d"]==basecut[ind] and float(row["loss"]) <= .25
        if z==0:
            assert abs(float(row['tree'])-float(original[ind]['original'])) < 1e-13
assert max(float(r['strip_error']) for r in stressmid) < 3.78e-8
worst = max(stressmid, key=lambda r:float(r['base_error']))
assert float(worst['base'])<float(worst['tree']) and format(float(worst['base_error']),'.7f') in tex
for i,sample in enumerate(('ECB_HKD','H10_HKD','ECB_GBP')):
    data = [r for r in midfx if r["sample"]==sample]
    cols = [format(median(int(r[k]) for r in data),'.1f') for k in ('d','D')]
    cols += [str(sum(int(r['D'])==129 and float(r['z'])==0 for r in data))]
    cols += [format(max(float(r[k]) for r in data),'.6f') for k in ('tree_error','base_error')]
    m,e = format(max(float(r["strip_error"]) for r in data),'.2e').split('e')
    cols += [r'\('+m+r'\times10^{'+str(int(e))+r'}\)']
    assert tab('midfx')[i][1:] == cols, (tab('midfx')[i],cols)
case = max(midfx,key=lambda r:float(r["base_error"]))
assert (case['sample'],case['year'],float(case['z']))==("ECB_HKD","2015",1)
assert all(format(float(case[k]),'.8f') in tex for k in ('tree','base','benchmark'))
assert format(100*float(case['tree_error']),'.2f') in tex
cost = rows("query_cost")
assert [r['method'] for r in cost]==['time','swap','square','repaired','strip','shared']
units = 33**2
sizes = [units,units,225*units,227*units,245*units+33,33*15+2*units+33]
for i,r in enumerate(cost):
    assert (int(r['n']),float(r['q']),int(r['d']),int(r['queries']))==(64,.08,15,1296)
    assert int(r["payload_bytes"]) == 8*sizes[i]
    assert int(r["width"]) == (1,1,225,225,243,243)[i] and float(r['median_ms'])>0
    assert tab("cost")[i][1:] == [r["width"],format(int(r['payload_bytes']),","),
                                 format(float(r['median_ms']),'.4f'),format(float(r['max_error']),'.6f')]
assert abs(float(cost[-1]['max_error'])-float(cost[-2]['max_error']))<2e-14
assert len(re.findall(r'\\label\{tab:',tex))==9
lean_data = json.loads((root/'results/lean_check.json').read_text(encoding='utf-8'))
assert str(lean_data['named_theorems']) + ' named theorems' in tex
bib=re.findall(r'\\bibitem\{(\w+)\}',tex)
cited=set(v for block in re.findall(r'\\cite(?:\[[^\]]*\])?\{([^}]+)\}',tex) for v in block.split(','))
assert set(bib)==cited and len(set(bib))==len(bib)==37
for fn in re.findall(r'\\includegraphics\[[^\]]+\]\{([^}]+)\}',tex):
    assert (root/fn).stat().st_size>10000
print('Nine manuscript tables, selected prose, 37 references and experiment counts verified.')
