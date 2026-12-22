"""Shared fixtures. Run from the repository root: python -m pytest backend/tests"""
import os
import tempfile

import pytest

os.environ.setdefault('JWT_SECRET_KEY', 'test-only-secret-key-that-is-32-bytes-long')
os.environ['JOB_DB_PATH'] = os.path.join(tempfile.mkdtemp(), 'test.db')

from backend.run import app  # noqa: E402  (needs the env var first)
from backend.models.models import Application, JobListing, Users  # noqa: E402
from backend.utils.db import db  # noqa: E402
from backend.app.resources import auth  # noqa: E402


@pytest.fixture()
def client():
    app.config['TESTING'] = True
    auth._failed_logins.clear()
    with app.app_context():
        Application.query.delete()
        JobListing.query.delete()
        Users.query.filter(Users.email_id != 'RECRUITER@gmail.com').delete()
        db.session.commit()
    return app.test_client()
