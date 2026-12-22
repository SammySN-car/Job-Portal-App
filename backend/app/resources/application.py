"""Imports the Resource class from the flask_restful module. This class provides the necessary structure for defining resources within the application."""
from flask_restful import Resource
from flask import request
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.models.models import Application,JobListing,Users
from backend.utils.jwt_utils import recruiter_required,applicant_required
from backend.utils.http import json_body
from backend.app.resources import job as jobs
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload
import datetime

STATUSES=('pending','shortlisted','rejected')

class ApplyJob(Resource):
    @jwt_required()
    @applicant_required
    def post(self,lot_id=None):
        # lot_id comes from the legacy route /user/book/<id>.
        user_id=get_jwt_identity()
        data=json_body()
        job_id=data.get('job_id') or lot_id
        cover_letter=data.get('cover_letter')

        if not job_id:
            return {'message':'require job_id'},400
        # A list or dict here used to reach the query and 500; '7' is accepted as 7.
        if isinstance(job_id,bool) or not str(job_id).isdigit():
            return {'message':'job_id must be a whole number'},400
        job_id=int(job_id)
        if cover_letter is not None and not isinstance(cover_letter,str):
            return {'message':'cover_letter must be text'},400

        job=db.session.get(JobListing,job_id)
        if not job:
            return {'message':'job not found'},404
        if job.status=='closed':
            return {'message':'job is closed'},409
        if job.deadline<jobs.today():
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
        try:
            db.session.commit()
        except IntegrityError:
            # Two near-simultaneous submissions: the unique index rejects the second.
            db.session.rollback()
            return {'message':'already applied to this job'},409

        return {'message':'applied successfully'},201

class UpdateApplication(Resource):
    @jwt_required()
    @recruiter_required
    def put(self,application_id):
        status=json_body().get('status')

        if status not in STATUSES:
            return {'message':'invalid status'},400

        application=db.session.get(Application,application_id)
        # Only the recruiter who posted the job may decide on its applications.
        if not application or str(application.job.recruiter_id)!=str(get_jwt_identity()):
            return {'message':'application not found'},404

        application.status=status
        db.session.commit()

        return {'message':'application status updated successfully'},200

class WithdrawApplication(Resource):
    @jwt_required()
    @applicant_required
    def delete(self,application_id):
        application=db.session.get(Application,application_id)
        if not application or str(application.applicant_id)!=str(get_jwt_identity()):
            return {'message':'application not found'},404
        if application.status!='pending':
            return {'message':'only applications still in review can be withdrawn'},409
        db.session.delete(application)
        db.session.commit()
        return {'message':'application withdrawn'},200

class ViewApplications(Resource):
    """Applications the caller sent (applicant) or received (recruiter).
    Optional filters: status, job_id."""

    @jwt_required()
    def get(self):
        user_id=get_jwt_identity()
        user=db.session.get(Users,int(user_id))
        if user is None:
            return {'message':'account not found, please log in again'},401

        if user.role=='recruiter':
            query=Application.query.join(JobListing).filter(JobListing.recruiter_id==int(user_id))
        else:
            query=Application.query.filter_by(applicant_id=int(user_id))

        status=request.args.get('status')
        if status:
            if status not in STATUSES:
                return {'message':'status must be one of '+', '.join(STATUSES)},400
            query=query.filter(Application.status==status)
        job_id=request.args.get('job_id')
        if job_id:
            if not job_id.isdigit():
                return {'message':'job_id must be a whole number'},400
            query=query.filter(Application.job_id==int(job_id))

        all_apps=[]
        # Load each row's job and applicant in the same query, not two extra queries per row.
        query=query.options(joinedload(Application.job),joinedload(Application.applicant))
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
