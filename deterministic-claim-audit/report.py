"""Readable digest derived from actual audit output, never a second verdict engine."""
from fractions import Fraction

def summary(r):
    inv=r['inversion']; counts=inv['enumeration']; n=sum(x['cases'] for x in counts.values()); bad=sum(x['violates_minus_one'] for x in counts.values()); f=r['fish']; b=r['benchmarks']; c=r['clustering']; x=r['xenobot']; s=r['scores']
    return '\n'.join([
        f"DETERMINISTIC CLAIM AUDIT {r['version']} | {r['upstream_commit'][:12]}",
        f"1 INVERSION: {bad:,}/{n:,} tested inverted exchanges violate delta=-1; minimal delta={inv['delta']}; C matched {inv['C_per_exchange_records_checked']:,} individual records.",
        f"2 BENCHMARKS: {b['literal_status_count']} literal EXECUTED statuses; {b['equal_displayed_values']} exact displayed matches; {b['illustrative_thresholds_pct']['5']}/14 within illustrative 5%.",
        f"3 FISH: n={f['n']}; full={f['median_full30']}; nearest={f['median_nearest']}; reduction={f['relative_reduction_pct']}%; p={f['one_sided_p_normal_approx']}; alpha={f['alpha']}; H2 pass={f['registered_H2_pass']}.",
        f"4 CLUSTERING: stable adjacency {c['stable_sort_example']['adjacency_before']} -> {c['stable_sort_example']['adjacency_after']}; balanced null={c['fixed_40_40_N80']} per pair, {c['N_normalization']} per cell.",
        f"5 XENOBOT: stipulated centers and maxima {x['centers_and_grid_maxima']}; eta(65)={x['eta_at_65']}; schematic only.",
        f"6 SCORES: means {', '.join(m['rounded_mean_pct']+'%' for m in s['means'])}; equal-likelihood Bayes factors {s['equal_likelihood_bayes_factors']}; lower-bound examples are illustrative.",
        'Execution success is not scientific acceptance. JSON on stdout; this summary on stderr.' ])
