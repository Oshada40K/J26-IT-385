"""Fit vs market demand: crosswalk, demand levels and salaries from (stubbed) Market Pulse data."""
import json
import unittest
from pathlib import Path
from unittest import mock

from app.component03_career import market_fit

CATALOGUE = Path(market_fit.__file__).parent / 'job_matching_training_output' / 'preprocessing_catalogue.json'


def trending(market, limit=50):
    careers = [{'rank': 1, 'career': 'Software Engineer', 'active_listings': 437, 'share_pct': 30.0, 'new_postings': 90,
                'growth': {'pct': None}},
               {'rank': 2, 'career': 'Frontend Developer', 'active_listings': 70, 'share_pct': 5.0, 'new_postings': 12, 'growth': None},
               {'rank': 3, 'career': 'QA / Test Engineer', 'active_listings': 28, 'share_pct': 2.0, 'new_postings': 4, 'growth': None}]
    return {'status': 'ready', 'snapshot_date': '2026-11-28', 'last_updated': 'x', 'careers': careers, 'tracked_careers': 3}


def salaries(market):
    return {'min_sample': 5, 'careers': [{'career': 'Software Engineer', 'median': 180000, 'p25': 159925, 'p75': 210480, 'sample_size': 43}],
            'insufficient': [{'career': 'QA / Test Engineer', 'sample_size': 2}]}


RATE = {'usd_to_lkr': 300.0, 'as_of': '2026-11-28', 'source': 'test', 'source_url': 'x'}


@mock.patch.object(market_fit.exchange_rate, 'usd_to_lkr', lambda: RATE)
class MarketFitTests(unittest.TestCase):
    def test_exchange_rate_is_passed_through_or_none(self):
        with mock.patch.object(market_fit.market, 'trending', trending), mock.patch.object(market_fit.market, 'salary_insights', salaries):
            self.assertEqual(market_fit.compute_market_fit([])['exchange_rate'], RATE)
            with mock.patch.object(market_fit.exchange_rate, 'usd_to_lkr', lambda: None):
                self.assertIsNone(market_fit.compute_market_fit([])['exchange_rate'])


class ExchangeRateTests(unittest.TestCase):
    def test_rate_fetch_failure_returns_none(self):
        from app.component03_career import exchange_rate as fx
        fx._cache.update(value=None, fetched=0.0, failed=0.0)
        with mock.patch.object(fx, '_fetch', side_effect=OSError('offline')):
            self.assertIsNone(fx.usd_to_lkr())
        fx._cache.update(value=None, fetched=0.0, failed=0.0)


@mock.patch.object(market_fit.exchange_rate, 'usd_to_lkr', lambda: RATE)
class CrosswalkAndDemandTests(unittest.TestCase):
    def test_crosswalk_uses_real_titles_and_careers(self):
        from app.market_pulse.taxonomy import CAREERS
        titles = {job['title'] for job in json.loads(CATALOGUE.read_text(encoding='utf-8'))['jobs']}
        self.assertTrue(set(market_fit.CROSSWALK) <= titles)
        self.assertTrue(set(market_fit.CROSSWALK.values()) <= set(CAREERS))

    def test_fit_and_demand_side_by_side(self):
        jobs = [{'ranking': 1, 'job': 'Software Developers', 'score': 42.1},
                {'ranking': 2, 'job': 'Software Quality Assurance Analysts and Testers', 'score': 42.0},
                {'ranking': 3, 'job': 'Civil Engineers', 'score': 20.0}]
        with mock.patch.object(market_fit.market, 'trending', trending), mock.patch.object(market_fit.market, 'salary_insights', salaries):
            body = market_fit.compute_market_fit(jobs)
        dev, qa, civil = body['jobs']
        self.assertEqual(dev['fit_score'], 42.1)                         # fit is the model score, untouched
        self.assertEqual(dev['demand']['remote']['active_listings'], 437)
        self.assertEqual(dev['demand']['remote']['demand_level'], 'high')
        self.assertEqual(dev['demand']['remote']['salary']['median'], 180000)
        self.assertEqual(qa['demand']['global']['demand_level'], 'low')
        self.assertIsNone(qa['demand']['global']['salary']['median'])     # too few salaries: no median invented
        self.assertIsNone(civil['market_career'])
        self.assertEqual(civil['demand'], {'sri_lanka': None, 'remote': None, 'global': None})

    def test_collecting_market_reports_no_numbers(self):
        with mock.patch.object(market_fit.market, 'trending', lambda m, limit=50: {'status': 'collecting'}):
            body = market_fit.compute_market_fit([{'ranking': 1, 'job': 'Software Developers', 'score': 40}])
        self.assertTrue(all(m['status'] == 'collecting' for m in body['markets']))
        self.assertTrue(all(v is None for v in body['jobs'][0]['demand'].values()))
