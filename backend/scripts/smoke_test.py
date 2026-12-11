"""Check readiness and all component APIs using only the Python standard library."""
import json
import sys
import time
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import urlopen


def get(base_url, path):
    with urlopen(base_url.rstrip('/') + path, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f'{path}: HTTP {response.status}')
        return json.load(response)


def verify(base_url):
    deadline = time.monotonic() + 180
    while True:
        try:
            if get(base_url, '/health') == {'status': 'healthy'}:
                break
        # Not ready yet. While the app starts, Docker's port proxy may accept and then reset the
        # connection (ConnectionResetError), so every connection-level error means "try again".
        except (OSError, HTTPException, ValueError):
            pass
        if time.monotonic() >= deadline:
            raise RuntimeError('Backend did not become healthy within 180 seconds')
        time.sleep(3)

    assert get(base_url, '/')['status'] == 'running'
    technical = get(base_url, '/api/skill/profile')
    soft = get(base_url, '/api/personality/profile')
    assert technical['candidate_id'] == soft['candidate_id']
    assert technical['schema_version'] == soft['schema_version'] == '1.0'
    best = get(base_url, '/api/career/best-job')
    top = get(base_url, '/api/career/top-jobs')
    explanation = get(base_url, '/api/career/explanation')
    assert best['candidate_id'] == top['candidate_id'] == explanation['candidate_id'] == technical['candidate_id']
    assert len(top['jobs']) == 5
    assert [job['ranking'] for job in top['jobs']] == [1, 2, 3, 4, 5]
    assert best['best_job'] == top['jobs'][0]['job']
    assert all(set(job) == {'ranking', 'job', 'score'} for job in top['jobs'])
    assert all(0 <= job['score'] <= 100 for job in top['jobs'])
    assert [job['score'] for job in top['jobs']] == sorted((job['score'] for job in top['jobs']), reverse=True)
    # The documented fields must be there; Component 3 may add more (e.g. key_reasons, skills_to_learn).
    required = {'candidate_id', 'onet_version', 'model_type', 'score_meaning', 'eligible_occupations', 'explanation'}
    assert required <= set(explanation), f'/api/career/explanation lacks {sorted(required - set(explanation))}'
    assert isinstance(explanation['explanation'], str) and explanation['explanation']
    assert get(base_url, '/api/roadmap/test')['status'] == 'working'
    schema = get(base_url, '/openapi.json')
    assert '/api/career/top-jobs' in schema['paths']
    for endpoint in ['best-job', 'top-jobs', 'explanation']:
        path = '/api/career/' + endpoint
        parameters = schema['paths'][path]['get'].get('parameters', [])
        assert any(p['name'] == 'candidate_id' and p['in'] == 'query' for p in parameters), (
            f'{path}: deployed backend lacks candidate_id support; deploy the updated Component 3 code')
        # An unknown, unauthenticated candidate must never receive sample results.
        try:
            get(base_url, path + '?candidate_id=smoke_nonexistent_candidate')
        except HTTPError as exc:
            assert exc.code in {401, 403, 404, 409, 422, 502}, f'{path}: unexpected HTTP {exc.code}'
        else:
            raise AssertionError(f'{path}: ignored candidate_id and returned a successful recommendation')
    print('PASS: health, fixtures, career inference, rankings, explanation, roadmap, candidate isolation and OpenAPI')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python scripts/smoke_test.py <backend-base-url>')
    verify(sys.argv[1])
