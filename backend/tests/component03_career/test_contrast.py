"""Contrastive "Why not X?" API: exact SHAP differences between the best job and a chosen job."""
import copy
import json
from pathlib import Path

from app.component03_career import contrast, insights, service
from app.component03_career.job_matching_training_output import inference
from app.component03_career.profile_adapter import adapt_technical_profile
from tests import test_career_integration as career_tests


ASSESSMENT = json.loads((Path(__file__).parent / 'fixtures' / 'component01_assessment.json').read_text(encoding='utf-8-sig'))
CANDIDATE = ASSESSMENT['candidate_id']
DETAILS = '/api/component01/skills/' + CANDIDATE + '/details'


class ContrastTests(career_tests.CareerIntegrationTests):
    def live_inputs(self):
        self.data[DETAILS] = copy.deepcopy(ASSESSMENT)
        return {'params': {'candidate_id': CANDIDATE}, 'headers': {'Authorization': 'Bearer test-candidate-token'}}

    def model_inputs(self):
        soft = {**self.profiles['/api/personality/profile'], 'candidate_id': CANDIDATE}
        return soft, adapt_technical_profile(ASSESSMENT)

    def codes(self):
        soft, tech = self.model_inputs()
        result = service._predict(soft, tech)
        return soft, tech, result

    def test_occupations_lists_the_catalogue(self):
        body = self.client.get('/api/career/occupations').json()
        self.assertEqual(body['count'], len(inference.jobs))
        self.assertEqual(body['occupations'][0], {'code': inference.jobs[0]['code'], 'title': inference.jobs[0]['title']})

    def test_differences_add_up_to_the_gap_and_match_core_apis(self):
        soft, tech, result = self.codes()
        runner = result['alternative_jobs'][0]
        options = self.live_inputs()
        response = self.client.get('/api/career/contrast', params={**options['params'], 'job': runner['onet_soc_code']},
                                   headers=options['headers'])
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body['best_job'], result['best_job']['job_title'])
        self.assertEqual(body['target_job'], runner['job_title'])
        self.assertEqual(body['best_score'], result['best_job']['match_score_0_to_100'])
        self.assertEqual(body['target_score'], runner['match_score_0_to_100'])
        self.assertEqual(body['target_rank'], 2)
        self.assertAlmostEqual(body['raw_gap'], result['best_job']['raw_model_score'] - runner['raw_model_score'], places=2)
        self.assertAlmostEqual(sum(f['difference'] for f in body['factors']), body['raw_gap'], delta=0.15)
        for factor in body['factors']:
            self.assertAlmostEqual(factor['difference'], factor['best_points'] - factor['target_points'], delta=0.011)
        # SHAP points for the best job equal the core explanation's.
        core = {f['feature']: f['shap_score_points'] for f in result['best_job']['all_shap_factors']}
        for factor in body['factors']:
            self.assertAlmostEqual(factor['best_points'], core[factor['feature']], delta=0.011)

    def test_moves_match_the_full_exported_pipeline(self):
        soft, tech, result = self.codes()
        target = result['alternative_jobs'][2]
        body = contrast.compute_contrast(soft, tech, result, target['onet_soc_code'])
        self.assertTrue(body['moves'])
        for move in body['moves'][:3]:
            key = inference.tech_key(move['technology'])
            changed = insights.apply_action(tech, {**move, 'key': key})
            full, _ = inference.recommend_jobs(soft, changed, n_alternatives=len(inference.jobs) - 1)
            ranked = [full['best_job'], *full['alternative_jobs']]
            found = next(job for job in ranked if job['onet_soc_code'] == target['onet_soc_code'])
            self.assertAlmostEqual(found['match_score_0_to_100'], move['new_score'], delta=0.02)
            self.assertEqual(found['rank'], move['new_rank'])

    def test_errors(self):
        soft, tech, result = self.codes()
        options = self.live_inputs()
        same = self.client.get('/api/career/contrast', params={**options['params'], 'job': result['best_job']['onet_soc_code']},
                               headers=options['headers'])
        self.assertEqual(same.status_code, 409)
        unknown = self.client.get('/api/career/contrast', params={**options['params'], 'job': '99-9999.99'},
                                  headers=options['headers'])
        self.assertEqual(unknown.status_code, 404)
