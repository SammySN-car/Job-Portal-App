"""Tests for job search, application filters/withdrawal, auth hardening and /health."""
from backend.app.resources import auth
from backend.models.models import Application
from backend.run import app
from backend.utils.db import db
from backend.tests.test_api import person, post_job


def titles(res):
    return sorted(j['title'] for j in res.get_json()['all_jobs'])


def test_job_search_filters(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    post_job(client, recruiter, title='Python dev', location='Pune', skills_required='python, flask',
             salary_min=10, salary_max=20)
    post_job(client, recruiter, title='Vue dev', location='Delhi', skills_required='vue, css',
             salary_min=30, salary_max=40)
    post_job(client, recruiter, title='Data analyst', company='Numbers Inc', location='Pune',
             skills_required='sql', salary_min=None, salary_max=None)
    a = person(client, 'a@example.com')

    def get(qs):
        return client.get('/books?' + qs, headers=a)

    assert titles(get('')) == ['Data analyst', 'Python dev', 'Vue dev']
    assert titles(get('q=vue')) == ['Vue dev']
    assert titles(get('q=numbers')) == ['Data analyst']
    assert titles(get('location=pune')) == ['Data analyst', 'Python dev']
    assert titles(get('skills=css,sql')) == ['Data analyst', 'Vue dev']
    assert titles(get('min_salary=25')) == ['Vue dev']
    assert titles(get('max_salary=15')) == ['Python dev']
    assert [j['title'] for j in get('sort=salary').get_json()['all_jobs']][:2] == ['Vue dev', 'Python dev']
    assert get('min_salary=lots').status_code == 400
    assert get('sort=random').status_code == 400


def test_job_search_pagination_is_opt_in(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    for i in range(5):
        post_job(client, recruiter, title=f'Job {i}')
    a = person(client, 'a@example.com')
    full = client.get('/books', headers=a).get_json()
    assert 'total' not in full and len(full['all_jobs']) == 5
    page = client.get('/books?page=2&per_page=2', headers=a).get_json()
    assert (page['page'], page['per_page'], page['total'], len(page['all_jobs'])) == (2, 2, 5, 2)
    assert client.get('/books?page=0', headers=a).status_code == 400


def test_applications_can_be_filtered(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    first = post_job(client, recruiter, title='First')
    second = post_job(client, recruiter, title='Second')
    a = person(client, 'a@example.com')
    client.post('/applications', headers=a, json={'job_id': first})
    client.post('/applications', headers=a, json={'job_id': second})
    apps = client.get('/user/home', headers=recruiter).get_json()['all_applications']
    client.put(f"/applications/{apps[0]['id']}/status", headers=recruiter, json={'status': 'shortlisted'})

    def only(qs, who=recruiter):
        return client.get('/user/home?' + qs, headers=who).get_json()['all_applications']

    assert len(only('status=shortlisted')) == 1 and len(only('status=pending')) == 1
    assert [x['job_id'] for x in only(f'job_id={first}', a)] == [first]
    assert client.get('/user/home?status=hired', headers=a).status_code == 400


def test_applicant_can_withdraw_pending_application_only(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, recruiter)
    a = person(client, 'a@example.com')
    other = person(client, 'b@example.com')
    client.post('/applications', headers=a, json={'job_id': job})
    app_id = client.get('/user/home', headers=a).get_json()['all_applications'][0]['id']
    assert client.delete(f'/applications/{app_id}', headers=other).status_code == 404
    assert client.delete(f'/applications/{app_id}', headers=recruiter).status_code == 403
    assert client.delete(f'/applications/{app_id}', headers=a).status_code == 200
    assert client.post('/applications', headers=a, json={'job_id': job}).status_code == 201
    app_id = client.get('/user/home', headers=a).get_json()['all_applications'][0]['id']
    client.put(f'/applications/{app_id}/status', headers=recruiter, json={'status': 'rejected'})
    assert client.delete(f'/applications/{app_id}', headers=a).status_code == 409


def test_database_rejects_duplicate_applications(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, recruiter)
    person(client, 'a@example.com')
    with app.app_context():
        from backend.models.models import Users
        uid = Users.query.filter_by(email_id='a@example.com').first().id
        db.session.add_all([Application(job_id=job, applicant_id=uid, applied_at='x'),
                            Application(job_id=job, applicant_id=uid, applied_at='x')])
        try:
            db.session.commit()
            raise AssertionError('duplicate application was stored')
        except Exception as e:
            db.session.rollback()
            assert 'UNIQUE' in str(e)


def test_register_validates_email_and_duplicates_ignore_case(client):
    base = {'full_name': 'X', 'password': 'pw', 'role': 'applicant'}
    assert client.post('/register', json={**base, 'email_id': 'not-an-email'}).status_code == 400
    assert client.post('/register', json={**base, 'email_id': 'Case@Example.com'}).status_code == 201
    assert client.post('/register', json={**base, 'email_id': 'case@example.com'}).status_code == 409
    assert client.post('/register', data='nope').status_code == 400


def test_repeated_failed_logins_are_throttled(client):
    person(client, 'locked@example.com')
    auth._failed_logins.clear()
    for _ in range(auth.LOGIN_MAX_FAILURES):
        assert client.post('/login', json={'email_id': 'locked@example.com', 'password': 'bad'}).status_code == 401
    assert client.post('/login', json={'email_id': 'locked@example.com', 'password': 'pw'}).status_code == 429
    auth._failed_logins.clear()
    assert client.post('/login', json={'email_id': 'locked@example.com', 'password': 'pw'}).status_code == 200


def test_health(client):
    assert client.get('/health').get_json() == {'status': 'ok'}
