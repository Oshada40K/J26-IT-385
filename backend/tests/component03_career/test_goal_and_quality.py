"""Dream-career goal mode and SHAP explanation-quality metrics."""
import copy
import json
from pathlib import Path

import numpy as np

from app.component03_career import explanation_quality as eq
from app.component03_career import goal, insights, service
from app.component03_career.evaluation import explanation_quality_report as report
from app.component03_career.job_matching_training_output import inference
from app.component03_career.profile_adapter import adapt_technical_profile
from tests import test_career_integration as career_tests

ASSESSMENT = json.loads((Path(__file__).parent / 'fixtures' / 'component01_assessment.json').read_text(encoding='utf-8-sig'))
CANDIDATE = ASSESSMENT['candidate_id']
DETAILS = '/api/component01/skills/' + CANDIDATE + '/details'
TRUCK = '53-3032.00'


class GoalAndQualityTests(career_tests.CareerIntegrationTests):
    def live(self):
        self.data[DETAILS] = copy.deepcopy(ASSESSMENT)
        return {'params': {'candidate_id': CANDIDATE}, 'headers': {'Authorization': 'Bearer test-candidate-token'}}

    def inputs(self):
        soft = {**self.profiles['/api/personality/profile'], 'candidate_id': CANDIDATE}
        tech = adapt_technical_profile(ASSESSMENT)
        return soft, tech, service._predict(soft, tech)

    def test_goal_steps_match_the_full_pipeline(self):
        soft, tech, result = self.inputs()
        body = goal.compute_goal(soft, tech, result, TRUCK)
        self.assertFalse(body['is_best'])
        self.assertTrue(body['steps'])
        changed = tech
        ranks = [body['start']['rank']]
        for step in body['steps']:
            changed = insights.apply_action(changed, {**step, 'key': inference.tech_key(step['technology'])})
            full, _ = inference.recommend_jobs(soft, changed, n_alternatives=len(inference.jobs) - 1)
            found = next(j for j in [full['best_job'], *full['alternative_jobs']] if j['onet_soc_code'] == TRUCK)
            self.assertEqual(found['rank'], step['new_rank'])
            self.assertAlmostEqual(found['match_score_0_to_100'], step['new_score'], delta=0.02)
            ranks.append(step['new_rank'])
        self.assertEqual(ranks, sorted(ranks, reverse=True))          # never moves backwards
        self.assertEqual(body['reaches_rank_1'], body['final']['rank'] == 1)

    def test_goal_api_and_best_job_goal(self):
        soft, tech, result = self.inputs()
        options = self.live()
        response = self.client.get('/api/career/goal', params={**options['params'], 'job': result['best_job']['onet_soc_code']},
                                   headers=options['headers'])
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertTrue(body['is_best'])
        self.assertEqual(body['steps'], [])
        self.assertEqual(self.client.get('/api/career/goal', params={'job': '99-9999.99'}).status_code, 404)

    def test_quality_metrics(self):
        options = self.live()
        response = self.client.get('/api/career/explanation-quality', **options)
        self.assertEqual(response.status_code, 200, response.text)
        best = response.json()['best']
        self.assertLess(best['additivity_error'], 1e-3)
        self.assertTrue(1 <= best['features_for_80'] <= best['features_for_90'] <= best['features'])
        self.assertGreater(best['deletion_drop_shap'], best['deletion_drop_random'])
        self.assertEqual(best['deletion_curve_shap'][0], best['deletion_curve_random'][0])
        self.assertTrue(-1 <= best['ablation_spearman'] <= 1)

    def test_spearman_and_report(self):
        self.assertAlmostEqual(eq.spearman([1, 2, 3], [3, 5, 9]), 1.0)
        self.assertAlmostEqual(eq.spearman([1, 2, 3], [9, 5, 3]), -1.0)
        self.assertEqual(eq.spearman([1, 1, 1], [1, 2, 3]), 0.0)
        result, rows = report.run(n_profiles=3, stability_profiles=1)
        self.assertEqual(result['profiles'], len(rows))
        self.assertIn('deletion_drop_shap', result['summary'])
        self.assertTrue(np.isfinite(result['summary']['ablation_spearman']['mean']))
