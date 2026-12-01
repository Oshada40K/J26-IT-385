"""Component 2 -> Component 03: a signed-in student's personality result drives the soft-skill scores."""
import copy
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.component02_personality import profile_store, soft_skill_mapping
from app.component03_career.job_matching_training_output import inference
from app.main import app
from tests import test_career_integration as career_tests

ASSESSMENT = json.loads((Path(__file__).parent / 'fixtures' / 'component01_assessment.json').read_text(encoding='utf-8-sig'))
CANDIDATE = ASSESSMENT['candidate_id']
DETAILS = '/api/component01/skills/' + CANDIDATE + '/details'
OWN = '/api/personality/profile/' + CANDIDATE
OUTGOING = {'OPN': 0.9, 'CON': 0.8, 'EXT': 0.9, 'AGR': 0.8, 'NEU': 0.1}
RESERVED = {'OPN': 0.2, 'CON': 0.2, 'EXT': 0.1, 'AGR': 0.2, 'NEU': 0.9}


class PersonalityMappingTests(career_tests.CareerIntegrationTests):
    def test_mapping_covers_the_models_18_soft_skills(self):
        skills = soft_skill_mapping.soft_skills(OUTGOING)
        self.assertEqual([s['name'] for s in skills], inference.SOFT_NAMES)
        self.assertTrue(all(1 <= s['level'] <= 5 for s in skills))
        for weights in soft_skill_mapping.WEIGHTS.values():
            self.assertAlmostEqual(sum(weights.values()), 1.0)
        speaking = lambda traits: next(s['level'] for s in soft_skill_mapping.soft_skills(traits) if s['name'] == 'Speaking')
        self.assertGreater(speaking(OUTGOING), speaking(RESERVED))
        with self.assertRaises(ValueError):
            soft_skill_mapping.soft_skills({'OPN': 0.5})

    def own_profile(self, traits):
        return {'schema_version': '1.0', 'candidate_id': CANDIDATE, 'soft_skills': soft_skill_mapping.soft_skills(traits)}

    def top(self):
        response = self.client.get('/api/career/top-jobs', params={'candidate_id': CANDIDATE},
                                   headers={'Authorization': 'Bearer test-candidate-token'})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_component03_uses_the_students_own_profile(self):
        self.data[DETAILS] = copy.deepcopy(ASSESSMENT)
        sample = self.top()
        self.assertNotIn('soft_source', sample)                     # no saved result: sample profile, same contract
        self.data[OWN] = self.own_profile(OUTGOING)
        outgoing = self.top()
        self.assertEqual(outgoing['soft_source'], 'component02')
        self.data[OWN] = self.own_profile(RESERVED)
        reserved = self.top()
        self.assertNotEqual([j['score'] for j in outgoing['jobs']], [j['score'] for j in reserved['jobs']])

    def test_skip_uses_the_cv_only_even_with_a_saved_profile(self):
        self.data[DETAILS] = copy.deepcopy(ASSESSMENT)
        sample = self.top()
        self.data[OWN] = self.own_profile(OUTGOING)
        skipped = self.client.get('/api/career/top-jobs', params={'candidate_id': CANDIDATE},
                                  headers={'Authorization': 'Bearer test-candidate-token', 'X-Career-Personality': 'skip'}).json()
        self.assertEqual(skipped['soft_source'], 'skipped')
        self.assertEqual([j['score'] for j in skipped['jobs']], [j['score'] for j in sample['jobs']])
        self.assertNotIn(OWN, self.seen[-2:])                          # the saved profile is not even fetched


class PersonalityStoreTests(career_tests.CareerIntegrationTests):
    def test_assess_saves_for_signed_in_candidate_and_profile_endpoint(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {'PERSONALITY_DATABASE_PATH': str(Path(temp) / 'p.sqlite3')}), \
                patch('app.component01_skill.repository.candidate_for_token', lambda token: 'cand-x' if token == 'good' else None), \
                patch('app.component01_skill.repository.latest_assessment', lambda cid: {'assessment_id': 'cv-1'}):
            client = TestClient(app)
            answers = {item['id']: 4 for item in client.get('/api/personality/questionnaire').json()['items']}
            anonymous = client.post('/api/personality/assess', json={'questionnaire': answers})
            self.assertEqual(anonymous.status_code, 200, anonymous.text)
            self.assertIsNone(anonymous.json()['saved_for_candidate'])
            self.assertIsNone(profile_store.load('cand-x'))
            saved = client.post('/api/personality/assess', json={'questionnaire': answers}, headers={'Authorization': 'Bearer good'})
            self.assertEqual(saved.json()['saved_for_candidate'], 'cand-x')
            own = client.get('/api/personality/profile/cand-x', headers={'Authorization': 'Bearer good'})
            self.assertEqual(own.status_code, 200, own.text)
            self.assertEqual(len(own.json()['soft_skills']), 18)
            self.assertEqual(client.get('/api/personality/profile/cand-x').status_code, 401)
            self.assertEqual(client.get('/api/personality/profile/other', headers={'Authorization': 'Bearer good'}).status_code, 403)


class PersonalityPerCvTests(career_tests.CareerIntegrationTests):
    def test_a_new_cv_needs_a_new_personality_assessment(self):
        current = {'id': 'assessment-cv-1'}
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {'PERSONALITY_DATABASE_PATH': str(Path(temp) / 'p.sqlite3')}), \
                patch('app.component01_skill.repository.candidate_for_token', lambda token: 'cand-y' if token == 'good' else None), \
                patch('app.component01_skill.repository.latest_assessment', lambda cid: {'assessment_id': current['id']}):
            client = TestClient(app)
            answers = {item['id']: 4 for item in client.get('/api/personality/questionnaire').json()['items']}
            client.post('/api/personality/assess', json={'questionnaire': answers}, headers={'Authorization': 'Bearer good'})
            auth = {'Authorization': 'Bearer good'}
            self.assertEqual(client.get('/api/personality/profile/cand-y', headers=auth).status_code, 200)
            current['id'] = 'assessment-cv-2'                     # the student uploads another CV
            response = client.get('/api/personality/profile/cand-y', headers=auth)
            self.assertEqual(response.status_code, 404)
            self.assertIn('previous CV', response.json()['detail'])
