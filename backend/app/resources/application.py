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
        # lot_id comes from the legacy route /user/book/<id>.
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

        db.session.add(Application(
            job_id=job_id,
            applicant_id=int(user_id),
            cover_letter=cover_letter,
            applied_at=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ))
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
            query=Application.query.join(JobListing).filter(JobListing.recruiter_id==int(user_id))
        else:
            query=Application.query.filter_by(applicant_id=int(user_id))

        all_apps=[]
        for a in query.order_by(Application.id.desc()).all():
            job,applicant=a.job,a.applicant
            all_apps.append({
                'id':a.id,'job_id':a.job_id,'job_title':job.title,
                'company':job.company,'applicant_id':a.applicant_id,
                'applicant_name':applicant.full_name,
                'applicant_email':applicant.email_id,
                'applicant_skills':applicant.skills,
                'applicant_resume':applicant.resume_link,
                'cover_letter':a.cover_letter,'status':a.status,'applied_at':a.applied_at,
                'location':job.location,'deadline':job.deadline,
                'skills_required':job.skills_required,'applicant_bio':applicant.bio
            })

        return {'message':'here are the details','all_applications':all_apps},200
