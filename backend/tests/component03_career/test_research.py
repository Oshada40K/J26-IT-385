"""Feedback and user-study endpoints: consent gate, pseudonymous storage, report."""
import os
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.auth import repository
from app.auth.profile import router as profile_router
from app.auth.router import router as auth_router
from app.component03_career import research
from app.component03_career.evaluation import research_report


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            'AUTH_DATABASE_PATH': str(Path(self.temp.name) / 'auth.sqlite3'),
            'AUTH_SECRET_KEY': secrets.token_urlsafe(48), 'AUTH_ALLOWED_ORIGINS': 'http://localhost:5173',
            'AUTH_COOKIE_SECURE': 'false', 'AUTH_COOKIE_SAMESITE': 'lax'})
        self.env.start()
        app = FastAPI()
        for router in (auth_router, profile_router, research.router):
            app.include_router(router)
        self.client = TestClient(app, headers={'Origin': 'http://localhost:5173'})
        account = {'full_name': 'Study Student', 'email': 'study@example.com', 'password': 'a long unique test passphrase'}
        self.assertEqual(self.client.post('/api/auth/register', json=account).status_code, 201)
        self.assertEqual(self.client.post('/api/auth/login', json=account).status_code, 200)
        self.vote = {'candidate_id': 'cand-1', 'job': 'Software Developers', 'ranking': 1, 'fit_score': 42.1, 'verdict': 'fits'}
        self.rating = {'section': 'why_not', 'clarity': 5, 'trust': 4, 'usefulness': 4, 'comment': ' Clear! '}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def consent(self, value):
        self.assertEqual(self.client.put('/api/auth/profile/consent', json={'research_use': value}).status_code, 200)

    def test_requires_login_and_consent(self):
        self.assertEqual(self.client.put('/api/auth/career-research/feedback', json=self.vote).status_code, 403)
        self.assertEqual(self.client.put('/api/auth/career-research/study', json=self.rating).status_code, 403)
        self.client.cookies.clear()
        self.assertEqual(self.client.get('/api/auth/career-research/study').status_code, 401)

    def test_feedback_and_study_round_trip_and_report(self):
        self.consent(True)
        self.assertEqual(self.client.put('/api/auth/career-research/feedback', json=self.vote).status_code, 200)
        self.assertEqual(self.client.put('/api/auth/career-research/feedback',
                                         json={**self.vote, 'job': 'Web Developers', 'ranking': 2, 'verdict': 'not_fit'}).status_code, 200)
        body = self.client.get('/api/auth/career-research/feedback', params={'candidate_id': 'cand-1'}).json()
        self.assertEqual(body, {'consent': True, 'items': {'Software Developers': 'fits', 'Web Developers': 'not_fit'}})
        self.assertEqual(self.client.put('/api/auth/career-research/study', json=self.rating).status_code, 200)
        self.assertEqual(self.client.get('/api/auth/career-research/study').json()['answers']['why_not']['comment'], 'Clear!')

        with repository.connection() as db:
            stored = db.execute('SELECT participant FROM c3_feedback').fetchall()
            self.assertTrue(all('study@example.com' not in row['participant'] for row in stored))   # pseudonymous
            report, comments = research_report.build(db)
        self.assertEqual(report['feedback']['answers'], 2)
        self.assertEqual(report['feedback']['agreement_rate']['mean'], 0.5)
        self.assertEqual(report['feedback']['precision_at_1'], 1.0)
        self.assertEqual(report['study']['why_not']['clarity']['mean'], 5.0)
        self.assertEqual(comments, [{'section': 'why_not', 'comment': 'Clear!'}])

        # Withdrawing consent removes this participant from every report.
        self.consent(False)
        with repository.connection() as db:
            report, _ = research_report.build(db)
        self.assertEqual(report['feedback']['answers'], 0)

    def test_clear_and_validation(self):
        self.consent(True)
        self.client.put('/api/auth/career-research/feedback', json=self.vote)
        self.client.put('/api/auth/career-research/feedback', json={**self.vote, 'verdict': 'clear'})
        self.assertEqual(self.client.get('/api/auth/career-research/feedback', params={'candidate_id': 'cand-1'}).json()['items'], {})
        self.assertEqual(self.client.put('/api/auth/career-research/study', json={**self.rating, 'trust': 9}).status_code, 422)
        self.assertEqual(self.client.put('/api/auth/career-research/study', json={**self.rating, 'section': 'nope'}).status_code, 422)
