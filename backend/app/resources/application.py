from flask_restful import Resource
from flask import request
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.models.models import Application,JobListing,Users
from backend.utils.jwt_utils import recruiter_required
import datetime

class ApplyJob(Resource):
    @jwt_required()
    def post(self):
        user_id=get_jwt_identity()
        data=request.get_json()
        job_id=data.get('job_id')
        cover_letter=data.get('cover_letter')

        if not job_id:
            return {'message':'require job_id'},400

        job=JobListing.query.get(job_id)
        if not job:
            return {'message':'job not found'},404
        if job.status=='closed':
            return {'message':'job is closed'},409

        existing=Application.query.filter_by(job_id=job_id,applicant_id=int(user_id)).first()
        if existing:
            return {'message':'already applied to this job'},409

        applied_at=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        application=Application(
            job_id=job_id,
            applicant_id=int(user_id),
            cover_letter=cover_letter,
            applied_at=applied_at
        )
        db.session.add(application)
        db.session.commit()

        return {'message':'applied successfully'},201

class UpdateApplication(Resource):
    @jwt_required()
    @recruiter_required
    def put(self,application_id):
        data=request.get_json()
        status=data.get('status')

        if status not in ['pending','shortlisted','rejected']:
            return {'message':'invalid status'},400

        application=Application.query.get(application_id)
        if not application:
            return {'message':'application not found'},404

        application.status=status
        db.session.commit()

        return {'message':'application status updated successfully'},200

class ViewApplications(Resource):
    @jwt_required()
    def get(self):
        user_id=get_jwt_identity()
        user=Users.query.get(int(user_id))

        if user.role=='recruiter':
            jobs=JobListing.query.filter_by(recruiter_id=int(user_id)).all()
            job_ids=[j.id for j in jobs]
            applications=Application.query.filter(Application.job_id.in_(job_ids)).all()
        else:
            applications=Application.query.filter_by(applicant_id=int(user_id)).all()

        all_apps=[]
        for a in applications:
            job=JobListing.query.get(a.job_id)
            applicant=Users.query.get(a.applicant_id)
            all_apps.append({
                'id':a.id,'job_id':a.job_id,'job_title':job.title if job else 'Unknown',
                'company':job.company if job else '','applicant_id':a.applicant_id,
                'applicant_name':applicant.full_name if applicant else 'Unknown',
                'applicant_email':applicant.email_id if applicant else '',
                'applicant_skills':applicant.skills if applicant else '',
                'applicant_resume':applicant.resume_link if applicant else '',
                'cover_letter':a.cover_letter,'status':a.status,'applied_at':a.applied_at
            })

        return {'message':'here are the details','all_applications':all_apps},200
