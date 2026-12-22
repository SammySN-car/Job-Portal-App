"""Regression tests for edge input and failure cases found in review."""
from backend.app.resources import auth
from backend.tests.test_api import JOB, person, post_job


def test_login_ignores_email_case_and_surrounding_spaces(client):
    # Sign-up already treated emails case-insensitively; log-in used an exact match,
    # so someone who signed up as Ana@Example.com could not log in as ana@example.com.
    person(client, 'Ana@Example.com')
    for typed in ('ana@example.com', '  ANA@example.com '):
        res = client.post('/login', json={'email_id': typed, 'password': 'pw'})
        assert res.status_code == 200, typed


def test_non_string_auth_fields_are_rejected_not_500(client):
    assert client.post('/login', json={'email_id': 5, 'password': 'pw'}).status_code == 400
    assert client.post('/login', json={'email_id': 'a@example.com', 'password': 123}).status_code == 400
    base = {'full_name': 'X', 'email_id': 'x@example.com', 'password': 'pw', 'role': 'applicant'}
    assert client.post('/register', json={**base, 'full_name': 7}).status_code == 400
    assert client.post('/register', json={**base, 'password': 123}).status_code == 400
    assert client.post('/register', json={**base, 'skills': ['python']}).status_code == 400
    assert client.post('/register', json=['not', 'an', 'object']).status_code == 400
    assert client.post('/login', json=['nope']).status_code == 400


def test_profile_update_rejects_non_string_fields(client):
    a = person(client, 'a@example.com', skills='python')
    assert client.put('/me', headers=a, json={'full_name': 'A', 'skills': ['sql']}).status_code == 400
    assert client.put('/me', headers=a, json=[1, 2]).status_code == 400
    assert client.get('/me', headers=a).get_json()['profile']['skills'] == 'python'


def test_expired_login_failures_are_forgotten(client, monkeypatch):
    for i in range(3):
        client.post('/login', json={'email_id': f'ghost{i}@example.com', 'password': 'bad'})
    assert len(auth._failed_logins) == 3
    monkeypatch.setattr(auth, 'LOGIN_WINDOW_SECONDS', -1)
    for i in range(3):
        auth._recent_failures(('127.0.0.1', f'ghost{i}@example.com'))
    assert auth._failed_logins == {}


def _titles(client, headers, qs):
    return sorted(j['title'] for j in client.get('/books?' + qs, headers=headers).get_json()['all_jobs'])


def test_skill_filter_matches_whole_skills(client):
    # 'java' used to match every 'javascript' job because it was a substring search.
    r = person(client, 'r@example.com', 'recruiter')
    post_job(client, r, title='JS', skills_required='JavaScript, Vue')
    post_job(client, r, title='Java', skills_required='Java,  Spring')
    post_job(client, r, title='ML', skills_required='Machine Learning, python')
    a = person(client, 'a@example.com')
    assert _titles(client, a, 'skills=java') == ['Java']
    assert _titles(client, a, 'skills=JAVASCRIPT') == ['JS']
    assert _titles(client, a, 'skills=machine learning') == ['ML']
    assert _titles(client, a, 'skills=spring,vue') == ['JS', 'Java']


def test_search_treats_like_wildcards_literally(client):
    r = person(client, 'r@example.com', 'recruiter')
    post_job(client, r, title='Equity 100% remote')
    post_job(client, r, title='Backend engineer')
    a = person(client, 'a@example.com')
    assert _titles(client, a, 'q=100%25') == ['Equity 100% remote']
    assert _titles(client, a, 'q=_') == []


def test_listing_and_applying_agree_on_today(client, monkeypatch):
    # Listing used SQLite's UTC date('now') and applying used the local date, so near
    # midnight a job could be listed but refuse applications, or the reverse.
    from backend.app.resources import job as job_module
    r = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, r, deadline='2099-01-01')
    a = person(client, 'a@example.com')
    monkeypatch.setattr(job_module, 'today', lambda: '2099-01-02')
    assert _titles(client, a, '') == []
    assert client.post('/applications', headers=a, json={'job_id': job}).status_code == 409


def test_bad_job_and_application_payloads_are_400_not_500(client):
    r = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, r)
    a = person(client, 'a@example.com')
    for bad in ([job], {'id': job}, 'abc', True):
        assert client.post('/applications', headers=a, json={'job_id': bad}).status_code == 400, bad
    assert client.post('/applications', headers=a, json={'job_id': job, 'cover_letter': ['x']}).status_code == 400
    assert client.post('/applications', headers=a, json=[job]).status_code == 400
    assert client.post('/applications', headers=a, json={'job_id': str(job)}).status_code == 201
    assert client.post('/admin/add_lot', headers=r, json=['x']).status_code == 400
    assert client.post('/admin/add_lot', headers=r, json={**JOB, 'title': 5}).status_code == 400


def test_salaries_must_be_whole_non_negative_numbers(client):
    r = person(client, 'r@example.com', 'recruiter')
    for bad in (-5, 12.5, True, 'ten'):
        assert client.post('/admin/add_lot', headers=r, json={**JOB, 'salary_min': bad}).status_code == 400, bad
    assert client.post('/admin/add_lot', headers=r, json={**JOB, 'salary_min': 12.0, 'salary_max': '20'}).status_code == 201
