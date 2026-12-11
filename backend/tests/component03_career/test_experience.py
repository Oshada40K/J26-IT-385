"""Experience mode: a CV with no tools (doctor) is matched from job titles and knowledge areas."""
import copy
import json
from pathlib import Path

from app.component01_skill.services.career_evidence import extract_career_evidence
from app.component01_skill.services.skill_extractor import extract_skills
from app.component03_career import experience
from tests import test_career_integration as career_tests

ASSESSMENT = json.loads((Path(__file__).parent / 'fixtures' / 'component01_assessment.json').read_text(encoding='utf-8-sig'))
CANDIDATE = ASSESSMENT['candidate_id']
DETAILS = '/api/component01/skills/' + CANDIDATE + '/details'
DOCTOR_CV = """Dr. Example Person (MBBS)
Profile:
Consultant Obstetrician and Gynaecologist with 12 years of medical practice.
Highly competent in gynaecological surgeries like hysterectomy and laparoscopic surgery.
Work Experience:
2014 - to date. Hospital Consultant, Department of Obstetrics and Gynaecology, Teaching Hospital.
2008 - 2011. Registrar, Department of Obstetrics and Gynaecology.
Education:
2003 Bachelor of Medicine and Bachelor of Surgery (M.B.,B.S.)
Referees:
Prof. Someone, Gynaecological Oncology Unit, Department of Obstetrics and Gynaecology.
"""


class ExperienceModeTests(career_tests.CareerIntegrationTests):
    def setUp(self):
        super().setUp()
        evidence = extract_career_evidence(DOCTOR_CV)
        self.data[DETAILS] = {**copy.deepcopy(ASSESSMENT), 'skills': [], 'career_evidence': evidence}
        self.options = {'params': {'candidate_id': CANDIDATE}, 'headers': {'Authorization': 'Bearer test-candidate-token'}}

    def get(self, path, **params):
        return self.client.get(path, params={**self.options['params'], **params}, headers=self.options['headers'])

    def test_component1_finds_titles_not_tools(self):
        skills, _, _ = extract_skills(DOCTOR_CV)
        self.assertEqual(skills, {})
        evidence = extract_career_evidence(DOCTOR_CV)
        self.assertEqual(evidence['occupations'][0]['title'], 'Obstetricians and Gynecologists')
        self.assertEqual(evidence['knowledge_areas'][0]['area'], 'Medicine and Dentistry')

    def test_core_endpoints_in_experience_mode(self):
        best = self.get('/api/career/best-job').json()
        self.assertEqual((best['best_job'], best['mode']), ('Obstetricians and Gynecologists', 'experience'))
        top = self.get('/api/career/top-jobs').json()
        self.assertEqual(len(top['jobs']), 5)
        why = self.get('/api/career/explanation').json()
        self.assertAlmostEqual(sum(f['points'] for f in why['factors']), why['match_score'], delta=0.05)   # additive, exact
        self.assertTrue(why['evidence_sentences'])

    def test_supported_and_unsupported_sections(self):
        nurse = next(j['code'] for j in __import__('app.component03_career.job_matching_training_output.inference', fromlist=['jobs']).jobs
                     if j['title'] == 'Registered Nurses')
        contrast = self.get('/api/career/contrast', job=nurse).json()
        self.assertAlmostEqual(sum(f['difference'] for f in contrast['factors']), contrast['raw_gap'], delta=0.05)
        self.assertIn('note', self.get('/api/career/goal', job=nurse).json())
        self.assertEqual(self.get('/api/career/transition', job=nurse).status_code, 200)
        for path in ('/api/career/insights', '/api/career/narrative', '/api/career/explanation-quality', '/api/career/effort'):
            response = self.get(path)
            self.assertEqual(response.status_code, 422, path)
            self.assertIn('EXPERIENCE_MODE', response.json()['detail'])

    def test_no_evidence_still_asks_for_tools(self):
        self.data[DETAILS] = {**copy.deepcopy(ASSESSMENT), 'skills': []}
        self.assertIn('NO_RECOGNISED_SKILLS', self.get('/api/career/top-jobs').json()['detail'])
        self.assertFalse(experience.has_evidence({'occupations': [], 'knowledge_areas': []}))
