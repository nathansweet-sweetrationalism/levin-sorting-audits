import ast
import itertools
import json
import unittest
from fractions import Fraction as F
import audit as a
import verify_upstream as v

class VerificationTests(unittest.TestCase):
    def test_minimal_counterexample(self):
        self.assertEqual(a.inversions((3,2,1)),3)
        self.assertEqual(a.inversions(a.swap((3,2,1),0,2)),0)
        for vals in itertools.permutations((1,2)):
            if vals[0]>vals[1]: self.assertEqual(a.delta_formula(vals,0,1),-1)
    def test_duplicate_endpoint_formula(self):
        for vals in [(2,2,1),(2,1,1),(3,2,3,1,1),(4,0,4,1)]:
            i,j=0,len(vals)-1
            self.assertEqual(a.delta_formula(vals,i,j),a.inversions(a.swap(vals,i,j))-a.inversions(vals))
    def test_formula_mutation_killed(self):
        self.assertNotEqual(-1,a.delta_formula((3,2,1),0,2))
        self.assertNotEqual(-1,a.delta_formula((2,2,1),0,2))
    def test_domain_rejection(self):
        for vals in [(1,2),(2,2)]:
            with self.assertRaises(ValueError): a.delta_formula(vals,0,1)
    def test_ranking_metamorphism(self):
        vals=(3,1,4,1,2)
        self.assertEqual(a.inversions(vals),a.inversions(tuple(5*x+13 for x in vals)))
        self.assertEqual(a.inversions(vals),a.merge_inversions(vals)[1])
    def test_two_rulers(self):
        r=a.two_rulers(); self.assertEqual(r['inversions'],[3,2]); self.assertEqual(r['adjacent_drops'],[1,2])
    def test_literal_status_and_mutation(self):
        s=a.read(a.VALIDATOR); orig=a.source_statuses(ast.parse(s))
        self.assertEqual(set(orig.values()),{'EXECUTED'}); self.assertEqual(len(orig),14)
        mut=s.replace('"status": "EXECUTED",','"status": "PASS" if relative_error_pct <= 5 else "FAIL",',1)
        self.assertIn('DYNAMIC_OR_UNKNOWN',a.source_statuses(ast.parse(mut)).values())
    def test_oracle_negative_control(self):
        self.assertTrue(a.threshold_verdict(F(0),F(5))); self.assertTrue(a.threshold_verdict(F(5),F(5)))
        self.assertFalse(a.threshold_verdict(F(900),F(5)))
        self.assertFalse(a.threshold_verdict(F(501,100),F(5)))
        with self.assertRaises(ValueError): a.threshold_verdict(F(-1),F(5))
    def test_saved_benchmark(self):
        b=a.benchmark_audit();self.assertEqual(b['equal_displayed_values'],0);self.assertEqual(b['illustrative_thresholds_pct']['5'],12)
    def test_fish_and_reversed_sign(self):
        x=a.fish_audit(); self.assertFalse(x['registered_H2_pass']);self.assertLess(float(x['median_full30']),float(x['median_nearest']))
        rows=json.loads((a.ROOT/'fixtures/fish_h2_cal_projection.json').read_text())['per_species']; f,n=([r[i] for r in rows] for i in (2,3))
        self.assertAlmostEqual(a.wilcoxon_normal(f,n)[2]+a.wilcoxon_normal(n,f)[2],1,places=12)
    def test_projection_filter(self):
        row=lambda sp,t: {'species':sp,'tau':t,'BDmax_over_SL':{'err_full30_cal':.1,'err_nearest_cal':.2,'err_consensus_cal':.3}}
        x={'hypotheses':{},'per_species':[row('near',49.9),row('boundary',50),{'species':'missing','tau':1}]}
        self.assertEqual(v.project_fish(x)['per_species'],[['near',49.9,.1,.2,.3]])
    def test_stable_null(self):
        r=a.stable_audit(); self.assertEqual(r['N_normalization'],'39/80');self.assertEqual(r['stable_sort_example']['adjacency_after'],'0')
    def test_gaussian(self):
        r=a.gaussian_audit(); self.assertEqual(r['centers_and_grid_maxima']['35'],[35]);self.assertEqual(r['centers_and_grid_maxima']['65'],[65])
    def test_arithmetic_and_identifiability(self):
        r=a.score_audit();self.assertEqual([m['rounded_mean_pct'] for m in r['means']],['77.6','88.1']);self.assertEqual(set(r['equal_likelihood_bayes_factors'].values()),{'1'});self.assertNotEqual(r['different_likelihood_positive_control']['success'],'1')
    def test_score_direction(self):
        r=a.score_direction_audit(); self.assertEqual([x['delta'] for x in r['interior_score_examples']],['-10','0','10']);self.assertEqual(r['zero_floor_examples'][0]['corrected'],'0')
    def test_source_integrity(self):
        m=a.sources();self.assertEqual(len(m['files']),11); self.assertNotEqual(a.git_blob(b'abc'),a.git_blob(b'abd'))

if __name__=='__main__': unittest.main()
