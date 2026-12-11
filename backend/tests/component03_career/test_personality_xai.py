"""Personality XAI: exact SHAP over the Big Five, LIME surrogate, agreement, flow and what-if."""
import copy
import json
from pathlib import Path

import numpy as np

from app.component02_personality import soft_skill_mapping
from app.component03_career import personality_xai as px
from app.component03_career import service
from app.component03_career.job_matching_training_output import inference
from app.component03_career.profile_adapter import adapt_technical_profile
from tests import test_career_integration as career_tests

ASSESSMENT = json.loads((Path(__file__).parent / 'fixtures' / 'component01_assessment.json').read_text(encoding='utf-8-sig'))
CANDIDATE = ASSESSMENT['candidate_id']
DETAILS = '/api/component01/skills/' + CANDIDATE + '/details'
OWN = '/api/personality/profile/' + CANDIDATE
TRAITS = {'OPN': 0.8, 'CON': 0.7, 'EXT': 0.3, 'AGR': 0.6, 'NEU': 0.4}


def own_profile(traits=TRAITS):
    return {'schema_version': '1.0', 'candidate_id': CANDIDATE, 'soft_skills': soft_skill_mapping.soft_skills(traits),
            'traits': traits, 'source': 'component02_assessment'}


class PersonalityXaiTests(career_tests.CareerIntegrationTests):
    def inputs(self):
        soft, tech = own_profile(), adapt_technical_profile(ASSESSMENT)
        return soft, tech, service._predict(soft, tech)

    def test_vectorised_scorer_matches_the_exported_pipeline(self):
        soft, tech, result = self.inputs()
        idx = [px.insights._job_index(j['onet_soc_code']) for j in [result['best_job'], *result['alternative_jobs']]]
        scorer = px.TraitScorer(soft, tech, idx)
        candidate, _ = inference.parse_candidate(soft, tech)
        expected = inference.candidate_matrix(candidate).iloc[idx].to_numpy()
        np.testing.assert_allclose(scorer.features(np.array([[TRAITS[t] for t in px.TRAITS]])).to_numpy(), expected, atol=1e-6)

    def test_shap_is_exact_and_lime_agrees(self):
        soft, tech, result = self.inputs()
        body = px.compute(soft, tech, result)
        self.assertEqual(len(body['jobs']), 5)
        for job in body['jobs']:
            total = sum(t['shap'] for t in job['traits'])
            self.assertAlmostEqual(total, job['personality_effect'], delta=0.01)          # efficiency
            self.assertAlmostEqual(job['score'], result['best_job']['match_score_0_to_100'] if job['ranking'] == 1 else job['score'], delta=0.01)
            self.assertGreater(job['personality_effect'], 0)                               # traits earn points vs the reference
            self.assertGreaterEqual(job['agreement']['spearman'], 0.5)
            self.assertGreaterEqual(job['agreement']['sign_agreement'], 0.8)
            self.assertTrue(0 <= job['agreement']['lime_r2'] <= 1)
        self.assertEqual(len(body['soft_flow']), 18)
        flow = body['soft_flow'][0]
        self.assertAlmostEqual(sum(flow['by_trait'].values()), flow['shap'], delta=0.01)

    def test_deterministic_and_what_if(self):
        soft, tech, result = self.inputs()
        first, second = px.compute(soft, tech, result), px.compute(soft, tech, result)
        self.assertEqual(first['jobs'], second['jobs'])
        more = px.compute(soft, tech, result, {'EXT': 1.0, 'AGR': 1.0})
        self.assertTrue(more['what_if'])
        self.assertIsNone(more['soft_flow'])
        self.assertGreaterEqual(more['jobs'][0]['score'], more['jobs'][0]['score_with_own_traits'] - 1e-6)

    def test_endpoint_needs_own_personality(self):
        self.data[DETAILS] = copy.deepcopy(ASSESSMENT)
        headers = {'Authorization': 'Bearer test-candidate-token'}
        params = {'candidate_id': CANDIDATE}
        missing = self.client.post('/api/career/personality-xai', params=params, headers=headers, json={})
        self.assertEqual(missing.status_code, 422)
        self.assertIn('PERSONALITY_REQUIRED', missing.json()['detail'])
        self.data[OWN] = own_profile()
        ok = self.client.post('/api/career/personality-xai', params=params, headers=headers, json={})
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(ok.json()['jobs'][0]['ranking'], 1)
        bad = self.client.post('/api/career/personality-xai', params=params, headers=headers, json={'traits': {'XYZ': 2}})
        self.assertEqual(bad.status_code, 422)
