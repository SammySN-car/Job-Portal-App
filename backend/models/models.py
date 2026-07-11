from backend.utils.db import db

class Users(db.Model):
    __tablename__='USERS'
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    full_name=db.Column(db.String,nullable=False)
    email_id=db.Column(db.String,unique=True,nullable=False)
    password=db.Column(db.String,nullable=False)
    role=db.Column(db.String,db.CheckConstraint("role in ('recruiter','applicant')"),nullable=False)
    resume_link=db.Column(db.String)
    skills=db.Column(db.String)
    bio=db.Column(db.String)

    jobs=db.relationship('JobListing',backref='recruiter',cascade='all,delete')
    applications=db.relationship('Application',backref='applicant',cascade='all,delete')

class JobListing(db.Model):
    __tablename__='JOB_LISTING'
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    recruiter_id=db.Column(db.Integer,db.ForeignKey('USERS.id',ondelete='CASCADE'),nullable=False)
    title=db.Column(db.String,nullable=False)
    description=db.Column(db.String,nullable=False)
    company=db.Column(db.String,nullable=False)
    location=db.Column(db.String,nullable=False)
    salary_min=db.Column(db.Integer)
    salary_max=db.Column(db.Integer)
    skills_required=db.Column(db.String)
    deadline=db.Column(db.String,nullable=False)
    status=db.Column(db.String,db.CheckConstraint("status in ('open','closed')"),nullable=False,default='open')

    applications=db.relationship('Application',backref='job',cascade='all,delete')

class Application(db.Model):
    __tablename__='APPLICATION'
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    job_id=db.Column(db.Integer,db.ForeignKey('JOB_LISTING.id',ondelete='CASCADE'),nullable=False)
    applicant_id=db.Column(db.Integer,db.ForeignKey('USERS.id',ondelete='CASCADE'),nullable=False)
    cover_letter=db.Column(db.String)
    status=db.Column(db.String,db.CheckConstraint("status in ('pending','shortlisted','rejected')"),nullable=False,default='pending')
    applied_at=db.Column(db.String,nullable=False)
