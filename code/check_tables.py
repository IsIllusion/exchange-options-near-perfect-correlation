"""Check the five printed tables, selected prose figures and source completeness."""
from pathlib import Path
import csv
import math
import json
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
shifts = rows('weighted_shifts')
assert len(shifts) == 12 and sum(int(r["shifts"]) for r in shifts) == 480
assert all(float(r["best_kappa"]) <= float(r["flat_kappa"])+1e-12 for r in shifts)
for i,(a,b,rho) in enumerate([(2,3,.5),(3,3,.875),(5,7,.5),(7,7,.5)]):
    r = next(r for r in shifts if (int(r["a"]), int(r["b"]), float(r["rho"])) == (a,b,rho))
    cells = [str(a), str(b), format(rho, ".3f")]
    cells += [format(float(r[k]),".4f") for k in ("flat_kappa","unshifted_kappa","best_kappa")]
    cells += [r["best_rank_1"], r["best_rank_2"]]
    assert tab("weights")[i] == cells
lean_data = json.loads((root/'results/lean_check.json').read_text(encoding='utf-8'))
assert str(lean_data['named_theorems']) + ' named theorems' in tex
bib=re.findall(r'\\bibitem\{(\w+)\}',tex)
cited=set(v for block in re.findall(r'\\cite(?:\[[^\]]*\])?\{([^}]+)\}',tex) for v in block.split(','))
assert set(bib)==cited and len(set(bib))==len(bib)==30
for fn in re.findall(r'\\includegraphics\[[^\]]+\]\{([^}]+)\}',tex):
    assert (root/fn).stat().st_size>10000
print('Five manuscript tables, selected prose, 30 references and experiment counts verified.')
