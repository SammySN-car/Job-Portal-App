"""Regression tests for edge input and failure cases found in review."""
from backend.app.resources import auth
from backend.tests.test_api import person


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
