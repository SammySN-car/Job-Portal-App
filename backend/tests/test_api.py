"""API regression tests. Run from the repository root: python -m pytest backend/tests"""
import os
import tempfile

import pytest

os.environ['JOB_DB_PATH'] = os.path.join(tempfile.mkdtemp(), 'test.db')

from backend.run import app  # noqa: E402  (needs the env var first)
from backend.models.models import Application, JobListing, Users  # noqa: E402
from backend.utils.db import db  # noqa: E402


@pytest.fixture()
def client():
    app.config['TESTING'] = True
    with app.app_context():
        Application.query.delete()
        JobListing.query.delete()
        Users.query.filter(Users.email_id != 'RECRUITER@gmail.com').delete()
        db.session.commit()
    return app.test_client()


def person(client, email, role='applicant', skills=''):
    res = client.post('/register', json={'full_name': email.split('@')[0], 'email_id': email, 'password': 'pw', 'role': role, 'skills': skills})
    assert res.status_code == 201, res.get_json()
    token = client.post('/login', json={'email_id': email, 'password': 'pw'}).get_json()['token']
    return {'Authorization': f'Bearer {token}'}


JOB = {'title': 'Backend engineer', 'description': 'APIs', 'company': 'Acme', 'location': 'Pune',
       'salary_min': 10, 'salary_max': 20, 'skills_required': 'python, flask', 'deadline': '2099-01-01'}


def post_job(client, recruiter, **changes):
    assert client.post('/admin/add_lot', headers=recruiter, json={**JOB, **changes}).status_code == 201
    return client.get('/admin/home', headers=recruiter).get_json()['my_jobs'][0]['id']


def test_applying_works_on_both_routes(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, recruiter)
    second = post_job(client, recruiter, title='Second')
    applicant = person(client, 'a@example.com')
    assert client.post(f'/user/book/{job}', headers=applicant, json={'job_id': job}).status_code == 201  # used to 500
    assert client.post('/applications', headers=applicant, json={'job_id': second}).status_code == 201
    assert client.post('/applications', headers=applicant, json={'job_id': job}).status_code == 409


def test_recruiters_only_manage_their_own_jobs_and_applications(client):
    owner = person(client, 'r@example.com', 'recruiter')
    other = person(client, 'o@example.com', 'recruiter')
    job = post_job(client, owner)
    applicant = person(client, 'a@example.com')
    client.post('/applications', headers=applicant, json={'job_id': job})
    app_id = client.get('/user/home', headers=owner).get_json()['all_applications'][0]['id']
    assert client.put(f'/admin/edit_lot/{job}', headers=other, json=JOB).status_code == 404
    assert client.delete(f'/admin/delete_lot/{job}', headers=other).status_code == 404
    assert client.put(f'/user/release/{app_id}', headers=other, json={'status': 'rejected'}).status_code == 404
    assert client.put(f'/applications/{app_id}/status', headers=owner, json={'status': 'shortlisted'}).status_code == 200


def test_past_deadline_jobs_are_hidden_and_closed_to_applications(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, recruiter, deadline='2000-01-01')
    applicant = person(client, 'a@example.com')
    assert client.get('/books', headers=applicant).get_json()['all_jobs'] == []
    assert client.post('/applications', headers=applicant, json={'job_id': job}).status_code == 409


def test_job_fields_are_validated(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    assert client.post('/admin/add_lot', headers=recruiter, json={**JOB, 'salary_min': 30}).status_code == 400
    assert client.post('/admin/add_lot', headers=recruiter, json={**JOB, 'deadline': 'soon'}).status_code == 400


def test_recruiters_cannot_apply(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, recruiter)
    assert client.post('/applications', headers=recruiter, json={'job_id': job}).status_code == 403


def test_profile_can_be_read_and_updated(client):
    applicant = person(client, 'a@example.com', skills='python')
    assert client.get('/me', headers=applicant).get_json()['profile']['skills'] == 'python'
    assert client.put('/me', headers=applicant, json={'full_name': 'A', 'skills': 'python, sql'}).status_code == 200
    assert client.get('/me', headers=applicant).get_json()['profile']['skills'] == 'python, sql'


def test_csv_export_produces_a_file(client):
    recruiter = person(client, 'r@example.com', 'recruiter')
    job = post_job(client, recruiter)
    applicant = person(client, 'a@example.com')
    client.post('/applications', headers=applicant, json={'job_id': job})
    name = client.get('/user/export_csv', headers=applicant).get_json()['file_name']
    res = client.get(f'/user/export_csv/{name}', headers=applicant)
    assert res.status_code == 200 and b'Backend engineer' in res.data
