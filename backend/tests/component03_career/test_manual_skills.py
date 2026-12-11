"""Empty Component 1 assessment (e.g. a doctor's CV): clear 422, then added tools give real results."""
import copy
import json
from pathlib import Path
from urllib.parse import quote

from tests import test_career_integration as career_tests

ASSESSMENT = json.loads((Path(__file__).parent / 'fixtures' / 'component01_assessment.json').read_text(encoding='utf-8-sig'))
CANDIDATE = ASSESSMENT['candidate_id']
DETAILS = '/api/component01/skills/' + CANDIDATE + '/details'
DOCTOR_TOOLS = [{'name': 'Epic Systems', 'level': 4}, {'name': 'MEDITECH', 'level': 3}, {'name': 'Cerner', 'level': 3}]


class ManualSkillTests(career_tests.CareerIntegrationTests):
    def request(self, path, assessment, tools=None):
        self.data[DETAILS] = assessment
        headers = {'Authorization': 'Bearer test-candidate-token'}
        if tools is not None:
            headers['X-Career-Manual-Skills'] = quote(json.dumps(tools))
        return self.client.get(path, params={'candidate_id': CANDIDATE}, headers=headers)

    def empty(self):
        return {**copy.deepcopy(ASSESSMENT), 'skills': []}

    def test_empty_cv_gives_a_clear_422_not_a_502(self):
        response = self.request('/api/career/top-jobs', self.empty())
        self.assertEqual(response.status_code, 422)
        self.assertIn('NO_RECOGNISED_SKILLS', response.json()['detail'])

    def test_added_tools_produce_medical_recommendations(self):
        response = self.request('/api/career/top-jobs', self.empty(), DOCTOR_TOOLS)
        self.assertEqual(response.status_code, 200, response.text)
        jobs = [job['job'] for job in response.json()['jobs']]
        self.assertTrue(any(word in ' '.join(jobs) for word in ('Nurse', 'Physician', 'Health')), jobs)
        insights = self.request('/api/career/insights', self.empty(), DOCTOR_TOOLS).json()
        self.assertEqual(insights['uncertainty']['confidence_counts']['low'], 3)     # self-reported = low evidence

    def test_added_tools_merge_with_cv_skills(self):
        base = self.request('/api/career/top-jobs', copy.deepcopy(ASSESSMENT)).json()
        merged = self.request('/api/career/top-jobs', copy.deepcopy(ASSESSMENT), [{'name': 'AutoCAD', 'level': 5}]).json()
        self.assertNotEqual([j['score'] for j in base['jobs']], [j['score'] for j in merged['jobs']])

    def test_bad_header_and_unknown_tools(self):
        self.assertEqual(self.request('/api/career/top-jobs', self.empty(), [{'name': 'x', 'level': 9}]).status_code, 422)
        unknown = self.request('/api/career/top-jobs', self.empty(), [{'name': 'Totally Unknown Tool', 'level': 3}])
        self.assertEqual(unknown.status_code, 422)
        self.assertIn('NO_RECOGNISED_SKILLS', unknown.json()['detail'])
        tools = self.client.get('/api/career/tools', params={'q': 'epic'}).json()['tools']
        self.assertEqual(tools[0]['name'], 'Epic Systems')
