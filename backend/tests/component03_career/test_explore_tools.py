"""Narrative check, sandbox, career map, effort plans, interest/knowledge fit and fairness."""
import copy
import json
from pathlib import Path

from app.component03_career import effort, narrative, onet_fit, sandbox, service, transition
from app.component03_career.evaluation import fairness_check
from app.component03_career.job_matching_training_output import inference
from app.component03_career.profile_adapter import adapt_technical_profile
from tests import test_career_integration as career_tests

ASSESSMENT = json.loads((Path(__file__).parent / 'fixtures' / 'component01_assessment.json').read_text(encoding='utf-8-sig'))
CANDIDATE = ASSESSMENT['candidate_id']
PHYSICIANS = '29-1215.00'


def code(title):
    return next(job['code'] for job in inference.jobs if job['title'] == title)


class ExploreToolTests(career_tests.CareerIntegrationTests):
    def inputs(self):
        soft = {**self.profiles['/api/personality/profile'], 'candidate_id': CANDIDATE}
        tech = adapt_technical_profile(ASSESSMENT)
        return soft, tech, service._predict(soft, tech)

    def test_narrative_is_fully_verified_and_detects_a_wrong_number(self):
        _, _, result = self.inputs()
        body = narrative.compute_narrative(result)
        self.assertEqual(body['verified'], body['total'])
        wrong = body['paragraph'].replace('raised your score by', 'raised your score by 9', 1)
        self.assertFalse(all(c['ok'] for c in narrative.verify(wrong, result['best_job'], result['eligible_occupations'])))

    def test_sandbox_without_changes_matches_the_recommendation(self):
        soft, tech, result = self.inputs()
        body = sandbox.compute_sandbox(soft, tech, [])
        self.assertEqual(body['jobs'][0]['job'], result['best_job']['job_title'])
        self.assertTrue(all(j['rank_change'] == 0 for j in body['jobs']))
        changed = sandbox.compute_sandbox(soft, tech, [{'name': 'Omnitracs', 'level': 5}, {'name': 'not a real tool', 'level': 3}])
        self.assertEqual(changed['unrecognised'], ['not a real tool'])
        self.assertIn('error', sandbox.compute_sandbox(soft, tech, [{'name': s['name'], 'level': 0} for s in tech['technical_skills']]))

    def test_transition_route_starts_at_best_and_ends_at_goal(self):
        soft, tech, result = self.inputs()
        body = transition.compute_transition(soft, tech, result, code('Civil Engineers'))
        self.assertTrue(body['reachable'])
        self.assertEqual(body['path'][0]['job'], result['best_job']['job_title'])
        self.assertEqual(body['path'][-1]['job'], 'Civil Engineers')
        self.assertEqual(len(body['steps']), len(body['path']) - 1)
        self.assertTrue(all(0 < s['similarity'] <= 1 for s in body['steps']))

    def test_effort_uses_component04_rule(self):
        soft, tech, result = self.inputs()
        body = effort.compute_effort(soft, tech, result)
        self.assertTrue(body['actions'])
        for row in body['actions']:
            stage = effort.c4_rules()[1][row['stage']]
            self.assertAlmostEqual(row['hours'], max(4.0, (row['to_level'] - row['from_level']) / 5 * stage), places=1)
        ordered = [row['gain_per_10h'] for row in body['actions']]
        self.assertEqual(ordered, sorted(ordered, reverse=True))
        self.assertIsNone(effort.hours_for('No Such Tool 123', 0, 3))

    def test_knowledge_fit_separates_doctors_from_nurses(self):
        soft, tech, result = self.inputs()
        body = onet_fit.knowledge_fit(soft, tech, result, ['Medicine and Dentistry'])
        fit = {row['job']: row['fit'] for row in body['best_knowledge_fit']}
        index = {j['title']: i for i, j in enumerate(inference.jobs)}
        data = onet_fit.data()
        area = data['areas'].index('Medicine and Dentistry')
        self.assertGreater(data['knowledge'][index['Family Medicine Physicians'], area], data['knowledge'][index['Registered Nurses'], area])
        self.assertTrue(all(v >= 0 for v in fit.values()))
        self.assertIn('error', onet_fit.knowledge_fit(soft, tech, result, ['Not an area']))

    def test_interest_fit_from_component02_traits(self):
        soft, tech, result = self.inputs()
        artistic = onet_fit.interest_fit(soft, tech, result, {'OPN': 1.0, 'CON': 0.5, 'EXT': 0.5, 'AGR': 0.5, 'NEU': 0.5})
        self.assertTrue(artistic['holland_code'].startswith('A'))
        self.assertEqual(len(artistic['recommended']), 5)
        self.assertTrue(all(0 <= row['fit'] <= 100 for row in artistic['best_interest_fit']))
        self.assertIn('error', onet_fit.interest_fit(soft, tech, result, {t: 0.5 for t in onet_fit.TRAITS}))

    def test_fairness(self):
        report = fairness_check.run(n_profiles=5)
        self.assertTrue(report['passed'], report)

    def test_new_routes(self):
        self.data['/api/component01/skills/' + CANDIDATE + '/details'] = copy.deepcopy(ASSESSMENT)
        options = {'params': {'candidate_id': CANDIDATE}, 'headers': {'Authorization': 'Bearer test-candidate-token'}}
        self.assertEqual(self.client.get('/api/career/narrative', **options).status_code, 200)
        self.assertEqual(self.client.get('/api/career/effort', **options).status_code, 200)
        self.assertEqual(self.client.post('/api/career/sandbox', json={'changes': []}, **options).status_code, 200)
        self.assertEqual(self.client.get('/api/career/transition', params={**options['params'], 'job': PHYSICIANS},
                                         headers=options['headers']).status_code, 200)
        self.assertEqual(self.client.post('/api/career/interest-fit', json={'traits': {'OPN': 2}}, **options).status_code, 422)
        self.assertEqual(len(self.client.get('/api/career/knowledge-areas').json()['areas']), 33)
        self.assertEqual(self.client.post('/api/career/knowledge-fit', json={'areas': ['Biology']}, **options).status_code, 200)
