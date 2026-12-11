"""Imports the Resource class from the flask_restful module. This class provides the necessary structure for defining resources within the application."""
from flask_restful import Resource
from flask import request
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.models.models import Application,JobListing,Users
from backend.utils.jwt_utils import recruiter_required,applicant_required
import datetime

class ApplyJob(Resource):
    @jwt_required()
    @applicant_required
    def post(self,lot_id=None):
        # lot_id belongs to the old route shape (/user/book/<id>); it was not accepted,
        # so every application failed with a 500.
        user_id=get_jwt_identity()
        data=request.get_json() or {}
        job_id=data.get('job_id') or lot_id
        cover_letter=data.get('cover_letter')

        if not job_id:
            return {'message':'require job_id'},400

        job=JobListing.query.get(job_id)
        if not job:
            return {'message':'job not found'},404
        if job.status=='closed':
            return {'message':'job is closed'},409
        if job.deadline<datetime.date.today().isoformat():
            return {'message':'the deadline for this job has passed'},409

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
        data=request.get_json() or {}
        status=data.get('status')

        if status not in ['pending','shortlisted','rejected']:
            return {'message':'invalid status'},400

        application=Application.query.get(application_id)
        # Only the recruiter who posted the job may decide on its applications.
        if not application or str(application.job.recruiter_id)!=str(get_jwt_identity()):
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
            applications=Application.query.filter(Application.job_id.in_(job_ids)).order_by(Application.id.desc()).all()
        else:
            applications=Application.query.filter_by(applicant_id=int(user_id)).order_by(Application.id.desc()).all()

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
                'cover_letter':a.cover_letter,'status':a.status,'applied_at':a.applied_at,
                'location':job.location if job else '','deadline':job.deadline if job else '',
                'skills_required':job.skills_required if job else '','applicant_bio':applicant.bio if applicant else ''
            })

        return {'message':'here are the details','all_applications':all_apps},200
