#!/usr/bin/env python3
"""Independent, deterministic audit of finite mathematical claims and archived data.
No third-party imports, no random sampling, no upstream execution.
"""
import argparse
import ast
import csv
import hashlib
import itertools
import json
import math
import re
import statistics
import subprocess
import tempfile
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / 'sources/manifest.json'
CLAIMS = 'docs/SUBSTACK_LEVIN_LATENT_SPACE_CLAIMS.md'
MAIN = 'docs/SUBSTACK_LEVIN_LATENT_SPACE_ARTICLE.md'
METRICS = 'sorting-morphogenesis/figures/platonic_claims_ablation_metrics.json'
BENCH = 'sorting-morphogenesis/figures/zhang_2025_validation_benchmarks.csv'
VALIDATOR = 'sorting-morphogenesis/validate_kymograph_and_paper.py'
XENOBOT = 'models/2020-kriegman-xenobot-evolutionary-biobots.py'
FISH = 'thompson_blind_test_results.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git_blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def sources():
    m = json.loads(MANIFEST.read_text(encoding='utf-8'))
    for p, item in m['files'].items():
        if 'local' in item:
            b = (ROOT / item['local']).read_bytes()
            require(len(b) == item['bytes'] and git_blob(b) == item['git_blob_sha1'] and
                    hashlib.sha256(b).hexdigest() == item['sha256'], 'Source identity mismatch: '+p)
        else:
            b = (ROOT / item['projection']).read_bytes()
            require(hashlib.sha256(b).hexdigest() == item['projection_sha256'], 'Projection checksum mismatch: '+p)
    return m


def read(path):
    return (ROOT / 'sources' / path).read_text(encoding='utf-8')


def inversions(a):
    return sum(x > y for i, x in enumerate(a) for y in a[i+1:])


def merge_inversions(a):
    if len(a) < 2:
        return list(a), 0
    l, lc = merge_inversions(a[:len(a)//2]); r, rc = merge_inversions(a[len(a)//2:])
    i = j = 0; out = []; total = lc + rc
    while i < len(l) and j < len(r):
        if l[i] <= r[j]:
            out.append(l[i]); i += 1
        else:
            out.append(r[j]); j += 1; total += len(l)-i
    return out + l[i:] + r[j:], total


def swap(a, i, j):
    b = list(a); b[i], b[j] = b[j], b[i]; return tuple(b)


def delta_formula(a, i, j):
    require(0 <= i < j < len(a) and a[i] > a[j], 'Expected ordered indices and inverted endpoints')
    hi, lo = a[i], a[j]
    k = sum(lo < z < hi for z in a[i+1:j])
    e = sum(z == lo or z == hi for z in a[i+1:j])
    return -1 - 2*k - e


def enumerate_swaps(records=None):
    counts = {kind: {'cases': 0, 'violates_minus_one': 0, 'uphill_or_flat': 0} for kind in ('adjacent','nonadjacent','duplicate_domain')}
    def check(a, duplicate):
        old = inversions(a)
        require(merge_inversions(a)[1] == old, 'Independent inversion oracle disagrees')
        for i in range(len(a)):
            for j in range(i+1, len(a)):
                if a[i] <= a[j]:
                    continue
                b = swap(a,i,j); d = inversions(b) - old
                require(merge_inversions(b)[1] - old == d == delta_formula(a,i,j), 'Delta oracle mismatch')
                kind = 'duplicate_domain' if duplicate else ('adjacent' if j==i+1 else 'nonadjacent')
                if records is not None:
                    records.append(f'{int(duplicate)}:{"".join(map(str,a))}:{i}:{j}:{d}')
                q = counts[kind]; q['cases'] += 1; q['violates_minus_one'] += d != -1; q['uphill_or_flat'] += d >= 0
    for n in range(2,8):
        for a in itertools.permutations(range(n)):
            check(a, False)
    for n in range(2,7):
        for a in itertools.product(range(3),repeat=n):
            if len(set(a)) < n:
                check(a, True)
    return counts


def source_statuses(tree):
    # Inspect only the named benchmark list. Do not import/execute upstream code.
    candidates = [n for n in ast.walk(tree) if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id=='benchmarks' and isinstance(n.value, ast.List)]
    require(len(candidates)==1, 'Unexpected validator structure')
    out = {}
    for d in candidates[0].value.elts:
        require(isinstance(d,ast.Dict),'Unexpected benchmark expression')
        vals = {k.value:v for k,v in zip(d.keys,d.values) if isinstance(k,ast.Constant)}
        key=ast.literal_eval(vals['benchmark_id']); status=vals['status']
        require(key not in out, 'Duplicate benchmark ID')
        out[key]=status.value if isinstance(status,ast.Constant) and isinstance(status.value,str) else 'DYNAMIC_OR_UNKNOWN'
    return out


def threshold_verdict(error, tolerance):
    require(error >= 0 and tolerance >= 0, 'Negative error or tolerance')
    return error <= tolerance


def benchmark_audit():
    status = source_statuses(ast.parse(read(VALIDATOR)))
    rows = list(csv.DictReader(read(BENCH).splitlines()))
    require(len(rows)==len(status)==14 and {r['benchmark_id'] for r in rows}==set(status),'Benchmark list mismatch')
    require(all(r['status']==status[r['benchmark_id']]=='EXECUTED' for r in rows),'Unexpected status or source change')
    records=[]
    for r in rows:
        a,b=F(r['published_value']),F(r['replicated_value']); require(a!=0,'Zero reference denominator')
        records.append({'id':r['benchmark_id'],'published':r['published_value'],'reproduced_displayed':r['replicated_value'],'reported_relative_error_pct':r['relative_error_pct'],'recomputed_from_rounded_values_pct':format(float(abs(b-a)/abs(a)*100),'.6f')})
    errors=[F(r['relative_error_pct']) for r in rows]
    return {'status':'EXECUTION_NOT_ACCEPTANCE','literal_status_count':len(status),'equal_displayed_values':sum(F(r['published_value'])==F(r['replicated_value']) for r in rows),'illustrative_thresholds_pct':{str(t):sum(threshold_verdict(e,F(t)) for e in errors) for t in (0,1,5,10,15,35)},'records':records,
            'interpretation':'No preregistered tolerance established here. Displayed inputs are rounded; use reported errors for sensitivity. Not a rerun of upstream simulations.'}


def wilcoxon_normal(a,b):
    # scipy upstream drops exact zero paired differences; rank absolute nonzero differences.
    # Midranks and tie correction. Same one-sided normal approximation, no continuity correction.
    require(len(a)==len(b), 'Unpaired arrays')
    d=[x-y for x,y in zip(a,b) if x!=y]; require(len(d)>=10,'Insufficient pairs')
    groups=Counter(abs(x) for x in d); positives=Counter(x for x in d if x>0)
    rank=0; w2=0
    for mag,k in sorted(groups.items()):
        w2 += positives[mag]*(2*rank+k+1); rank+=k
    n=len(d); w=F(w2,2); mu=F(n*(n+1),4)
    var=F(n*(n+1)*(2*n+1),24)-F(sum(k**3-k for k in groups.values()),48)
    require(var>0,'Degenerate signed-rank variance')
    z=float(w-mu)/math.sqrt(float(var))
    return n,w,0.5*math.erfc(-z/math.sqrt(2))


def fish_audit():
    x=json.loads((ROOT/'fixtures/fish_h2_cal_projection.json').read_text(encoding='utf-8'))
    rows=x['per_species']; require(len(rows)==1122 and len({r[0] for r in rows})==1122,'Unexpected species count')
    require(all(r[1]<50 and all(math.isfinite(v) and v>=0 for v in r[2:]) for r in rows),'Invalid fish row')
    f,n,c=([r[i] for r in rows] for i in (2,3,4)); fm,nm,cm=map(statistics.median,(f,n,c))
    h=x['hypotheses']['H2_cal']; count,w,p=wilcoxon_normal(f,n)
    require(count==h['n'] and math.isclose(fm,h['median_full30'],abs_tol=1e-15) and math.isclose(nm,h['median_nearest'],abs_tol=1e-15) and math.isclose(p,h['p_wilcoxon_less'],abs_tol=1e-12),'H2 recalculation disagrees')
    require((p<0.01 and fm<nm)==h['pass'],'Registered criterion disagrees')
    return {'status':'REVERSED_DESCRIPTIVE_DIRECTION','n':count,'median_full30':format(fm,'.12f'),'median_nearest':format(nm,'.12f'),'median_consensus':format(cm,'.12f'),'relative_reduction_pct':format((1-fm/nm)*100,'.9f'),'signed_rank_W_plus':str(w),'one_sided_p_normal_approx':format(p,'.12f'),'alpha':'0.01','registered_H2_pass':bool(p<0.01 and fm<nm),'direction':'full30 lower median error; superiority not established at alpha=.01','scope':'calibrated BDmax/SL, tau < 50 Myr; not raw specimen reprocessing or a replication'}


def neighbor_drops(a):
    return sum(x>y for x,y in zip(a,a[1:]))


def two_rulers():
    a=(2,4,1,3); b=swap(a,1,2)
    require((inversions(a),inversions(b),neighbor_drops(a),neighbor_drops(b))==(3,2,1,2), "Two-ruler control failed")
    return {"before":a,"after":b,"inversions":[inversions(a),inversions(b)],"adjacent_drops":[neighbor_drops(a),neighbor_drops(b)],"scope":"Adjacent swap, no frozen cells, same ascending objective; the operational metric changes without a rise in total inversions."}


def aggregation(labels):
    require(len(labels)>=2,'Need at least two labels')
    return F(sum(x==y for x,y in zip(labels,labels[1:])),len(labels)-1)


def stable_audit():
    a=[(2,'B'),(1,'B'),(2,'S'),(1,'S')]; b=sorted(a,key=lambda x:x[0])
    require(all([x for x in a if x[0]==k]==[x for x in b if x[0]==k] for k in {x[0] for x in a}),'Stability failure')
    values=[aggregation([x[1] for x in z]) for z in (a,b)]
    all4=[aggregation(l) for l in set(itertools.permutations('BBSS'))]
    exact=F(40*39+40*39,80*79)
    require(sum(all4,F(0))/len(all4)==F(1,3),'Finite baseline check')
    return {'status':'BASELINE_REQUIRES_ASSUMPTIONS','fixed_40_40_N80':str(exact),'N_normalization':str(exact*F(79,80)),'iid_fair':str(F(1,2)),'iid_N_normalization':str(F(79,160)),'stable_sort_example':{'before':a,'after':b,'adjacency_before':str(values[0]),'adjacency_after':str(values[1])},'four_cell_exhaustive_mean':str(sum(all4,F(0))/len(all4))}


def gaussian_audit():
    t=ast.parse(read(XENOBOT))
    expressions={
        'theta_deg':'np.linspace(0.0, 120.0, 25)',
        'eta_sweep':'6.0 + 12.5 * np.exp(-(((theta_deg - 65.0) / 26.0) ** 2))',
        'spill_penalty':'np.where(theta_deg > 85.0, np.exp(-(((theta_deg - 85.0) / 38.0) ** 2)), 1.0)',
        'compacted_cells_curve':'eta_sweep * spill_penalty * 3.0 * 4.0',
        'daughter_gens_curve':'np.floor(compacted_cells_curve / 55.0)',
    }
    for name, expected in expressions.items():
        assignments=[n for n in ast.walk(t) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id==name for x in n.targets)]
        expr=ast.dump(ast.parse(expected,mode='eval').body,include_attributes=False)
        require(any(ast.dump(n.value,include_attributes=False)==expr for n in assignments),'Sweep expression changed: '+name)
    grid=range(0,121,5)
    # exp is strictly increasing, so exact rational exponents suffice for ordering.
    def peak(center):
        scores={t:-F((t-center)**2,26**2) for t in grid}; m=max(scores.values());return [t for t in grid if scores[t]==m]
    # At theta=65, the Gaussian and spill factor each equal exactly 1.
    eta=F(6)+F(25,2); compacted=eta*3*4; daughters=compacted//55
    return {'status':'PARAMETER_STIPULATION','centers_and_grid_maxima':{str(c):peak(c) for c in (35,65,80)},'eta_at_65':str(float(eta)),'compacted_at_65':str(compacted),'floor_daughter_generations_at_65':daughters,'scope':'explicit schematic sweep; no conclusion about separate Stokes simulations or wet-lab optimum'}


def score_direction_audit():
    # A measurement limitation alone supplies no sign for a correction.
    # An exact zero on a nonnegative scale is a trivial floor; it may remain zero.
    observed=F(50)
    examples=[{'observed':str(observed),'corrected':str(v),'delta':str(v-observed)} for v in (F(40),F(50),F(60))]
    return {'zero_floor_examples':[{'observed':'0','corrected':str(v)} for v in (F(0),F(10))],
            'interior_score_examples':examples,'scope':'logical countermodels on a stipulated 0–100 scale; not estimates of the actual audit bias'}


def score_audit():
    body=read(MAIN); groups=re.findall(r'\((\d+(?:\.\d+)?%(?:\s*\+\s*\d+(?:\.\d+)?%){6})\)\s*/\s*7\s*=\s*(\d+(?:\.\d+)?)%',body)
    require(len(groups)==2,'Expected two seven-term score means')
    out=[]
    for group,printed in groups:
        vals=[F(x) for x in re.findall(r'\d+(?:\.\d+)?',group)]; mean=sum(vals,F(0))/len(vals)
        rounded=str((Decimal(mean.numerator)/Decimal(mean.denominator)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP))
        require(F(rounded)==F(printed),'Headline arithmetic changed or incorrect')
        out.append({'inputs':[str(v) for v in vals],'exact_mean_pct':str(mean),'rounded_mean_pct':rounded})
    # Exact probability countermodel: probabilities sum to 1; same predictions imply BF=1 for every outcome.
    base={'success':F(3,4),'failure':F(1,4)}; equivalent=base.copy(); different={'success':F(9,10),'failure':F(1,10)}
    bf={k:str(equivalent[k]/base[k]) for k in base}; control={k:str(different[k]/base[k]) for k in base}
    require(all(sum(m.values(),F(0))==1 for m in (base,equivalent,different)), 'Invalid likelihood model')
    return {'status':'ARITHMETIC_REPRODUCED; CAUSAL_INFERENCE_UNDERDETERMINED_IF_LIKELIHOODS_MATCH','means':out,'score_direction':score_direction_audit(),'equal_likelihood_bayes_factors':bf,'different_likelihood_positive_control':control,'scope':'conditional mathematical result, not measured Bayes factors for Dietz or Levin'}


def cross_check(counts, records):
    with tempfile.TemporaryDirectory(prefix='det-audit-') as tmp:
        exe=Path(tmp)/'oracle'
        subprocess.run(['cc','-std=c99','-O2','-Wall','-Wextra','-Werror',str(ROOT/'oracle.c'),'-o',str(exe)],check=True)
        result=json.loads(subprocess.check_output([str(exe)],text=True))
        require(result==counts,'Independent C oracle disagrees')
        observed=subprocess.check_output([str(exe),'--records'],text=True).splitlines()
        require(observed==records,'Independent C per-exchange records disagree')
    return True


def run(cross=False):
    m=sources(); claims=read(CLAIMS); main=read(MAIN)
    require('ΔI = −1` on every single swap' in claims and 'replicate 100%' in claims and 'nearest relative won by 4%' in claims and 'not a cutoff' in main,'Claim text binding failed')
    a=(3,2,1); b=swap(a,0,2); d=inversions(b)-inversions(a); require(d==-3,'Minimal counterexample failed')
    records=[] if cross else None
    counts=enumerate_swaps(records); require(counts['adjacent']['violates_minus_one']==0 and counts['nonadjacent']['violates_minus_one']>0 and not any(x['uphill_or_flat'] for x in counts.values()),'Unexpected exhaustive result')
    metric=json.loads(read(METRICS))['ablation_2_lyapunov_vs_monotonicity_error']; require(metric['selection_delta_I_range'][0]<-1 and metric['bubble_delta_I_every_swap']==-1,'No internal record contradiction')
    return {'version':'0.3.0','upstream_commit':m['commit'],'source_integrity':{'full_blobs_checked':sum('local' in v for v in m['files'].values()),'fish_projection_sha256_checked':True,'full_fish_blob_verified_locally':False},'inversion':{'status':'REFUTED_IF_UNRESTRICTED; ADJACENT_THEOREM_PRESERVED','before':a,'after':b,'I_before':inversions(a),'I_after':inversions(b),'delta':d,'upstream_selection_range':metric['selection_delta_I_range'],'enumeration':counts,'C_per_exchange_records_checked':len(records) if cross else 0,'C_cross_check':cross_check(counts, records) if cross else None},'two_rulers':two_rulers(),'benchmarks':benchmark_audit(),'fish':fish_audit(),'clustering':stable_audit(),'xenobot':gaussian_audit(),'scores':score_audit()}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cross-check',action='store_true');p.add_argument('--summary',action='store_true',help='Print a readable result digest to stderr; stdout stays JSON');args=p.parse_args();result=run(args.cross_check)
    if args.summary:
        from report import summary
        import sys
        print(summary(result),file=sys.stderr)
    print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
