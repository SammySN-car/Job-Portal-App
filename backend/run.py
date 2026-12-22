from flask import Flask
from flask_cors import CORS
from flask_restful import Api
from flask_jwt_extended import JWTManager
from backend.utils.db import db
import os
from werkzeug.security import generate_password_hash

app = Flask(__name__)
# Comma-separated list, for when the frontend is not served from the Vite dev server.
cors_origins = [o.strip() for o in os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(',') if o.strip()]
CORS(app, resources={r"/*": {"origins": cors_origins}}, supports_credentials=True)

app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY') or 'dev-only-change-me'
if not os.getenv('JWT_SECRET_KEY'):
    app.logger.warning('JWT_SECRET_KEY is not set: tokens are signed with a public default key')
app.config['JWT_TOKEN_LOCATION'] = ['headers']
app.config['JWT_HEADER_NAME'] = 'Authorization'
app.config['JWT_HEADER_TYPE'] = 'Bearer'
jwt = JWTManager(app)

# JOB_DB_PATH lets tests use a throwaway database.
db_path = os.getenv('JOB_DB_PATH') or os.path.join(os.path.dirname(__file__), 'data', 'job.db')
os.makedirs(os.path.dirname(db_path), exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
db.init_app(app)

from backend.models.models import Users, JobListing, Application
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

with app.app_context():
    db.create_all()
    # create_all skips tables that already exist, so add indexes to older databases here.
    for model in (JobListing, Application):
        for index in model.__table__.indexes:
            try:
                index.create(db.engine, checkfirst=True)
            except IntegrityError:
                app.logger.warning('Could not create %s: existing rows violate it', index.name)
    if not Users.query.filter_by(role='recruiter').first():
        db.session.add(Users(
            full_name='RECRUITER',
            email_id="RECRUITER@gmail.com",
            password=generate_password_hash('recruiter'),
            role='recruiter',
            skills='None',
            bio='Default Recruiter Profile'
        ))
        db.session.commit()

from backend.app.resources.auth import Register, Login, Profile
from backend.app.resources.job import AddJob, EditJob, DeleteJob, ViewJobs, MyJobs
from backend.app.resources.application import (ApplyJob, UpdateApplication, ViewApplications,
                                                WithdrawApplication)
from backend.app.resources.summary import RecruiterSummary, ApplicantSummary, CSVExport, CSVDownload

api = Api(app)


@app.get('/health')
def health():
    db.session.execute(text('SELECT 1'))
    return {'status': 'ok'}


api.add_resource(Register, '/register')
api.add_resource(Login, '/login')
api.add_resource(Profile, '/me')
api.add_resource(AddJob, '/admin/add_lot')
api.add_resource(EditJob, '/admin/edit_lot/<int:job_id>')
api.add_resource(DeleteJob, '/admin/delete_lot/<int:job_id>')
api.add_resource(ViewJobs, '/books')
api.add_resource(MyJobs, '/admin/home')
# The second path is kept for old clients.
api.add_resource(ApplyJob, '/applications', '/user/book/<int:lot_id>')
api.add_resource(WithdrawApplication, '/applications/<int:application_id>')
api.add_resource(UpdateApplication, '/applications/<int:application_id>/status',
                 '/user/release/<int:application_id>')
api.add_resource(ViewApplications, '/user/home')
api.add_resource(RecruiterSummary, '/admin/summary')
api.add_resource(ApplicantSummary, '/user/summary')
api.add_resource(CSVExport, '/user/export_csv')
api.add_resource(CSVDownload, '/user/export_csv/<string:file_name>')

if __name__ == '__main__':
    # The Werkzeug debugger runs arbitrary code from the browser, so it is opt-in.
    app.run(debug=os.getenv('FLASK_DEBUG') == '1', port=5000)
