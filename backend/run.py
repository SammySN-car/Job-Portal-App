from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_restful import Api
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from backend.utils.db import db
import os
from werkzeug.security import generate_password_hash

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "http://localhost:5173"}}, supports_credentials=True)

# Mail config (unused/stubs)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = ''
app.config['MAIL_PASSWORD'] = ''
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
mail = Mail(app)

# JWT config
app.config['JWT_SECRET_KEY'] = 'this-is-my-secret-key'
app.config['JWT_TOKEN_LOCATION'] = ['headers']
app.config['JWT_HEADER_NAME'] = 'Authorization'
app.config['JWT_HEADER_TYPE'] = 'Bearer'
jwt = JWTManager(app)

# Database config
db_path = os.path.join(os.path.dirname(__file__), 'data', 'job.db')
os.makedirs(os.path.dirname(db_path), exist_ok=True)  # ensure the folder exists
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
db.init_app(app)

from backend.models.models import Users, JobListing, Application

with app.app_context():
    db.create_all()
    print("✅ DB created")
    if not Users.query.filter_by(role='recruiter').first():
        password_val = 'recruiter'
        adm = Users(
            full_name='RECRUITER',
            email_id="RECRUITER@gmail.com",
            password=generate_password_hash(password_val),
            role='recruiter',
            skills='None',
            bio='Default Recruiter Profile'
        )
        db.session.add(adm)
        db.session.commit()
        print("✅ Recruiter superuser created")

# Resources
from backend.app.resources.auth import Register, Login
from backend.app.resources.job import AddJob, EditJob, DeleteJob, ViewJobs, MyJobs
from backend.app.resources.application import ApplyJob, UpdateApplication, ViewApplications
from backend.app.resources.summary import RecruiterSummary, ApplicantSummary, CSVExport, CSVDownload

api = Api(app)

api.add_resource(Register, '/register')
api.add_resource(Login, '/login')
api.add_resource(AddJob, '/admin/add_lot')  # Match user's frontend habit
api.add_resource(EditJob, '/admin/edit_lot/<int:job_id>')
api.add_resource(DeleteJob, '/admin/delete_lot/<int:job_id>')
api.add_resource(ViewJobs, '/books')  # View open jobs (User search)
api.add_resource(MyJobs, '/admin/home')  # Recruiter dashboard listings
api.add_resource(ApplyJob, '/user/book/<int:lot_id>')  # Apply to job (match route)
api.add_resource(UpdateApplication, '/user/release/<int:reservation_id>') # Recruiter update status (match route)
api.add_resource(ViewApplications, '/user/home') # View applications (user dashboard)
api.add_resource(RecruiterSummary, '/admin/summary')
api.add_resource(ApplicantSummary, '/user/summary')
api.add_resource(CSVExport, '/user/export_csv')
api.add_resource(CSVDownload, '/user/export_csv/<string:file_name>')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
