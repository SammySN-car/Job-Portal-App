from flask_restful import Resource
from flask import request
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.models.models import JobListing,Application
from backend.utils.jwt_utils import recruiter_required
from sqlalchemy import text

class AddJob(Resource):
    @jwt_required()
    @recruiter_required
    def post(self):
        data=request.get_json()
        title=data.get('title')
        description=data.get('description')
        company=data.get('company')
        location=data.get('location')
        salary_min=data.get('salary_min')
        salary_max=data.get('salary_max')
        skills_required=data.get('skills_required')
        deadline=data.get('deadline')

        if not all([title,description,company,location,deadline]):
            return {'message':'require all details'},400

        recruiter_id=get_jwt_identity()
        job=JobListing(
            recruiter_id=int(recruiter_id),
            title=title,
            description=description,
            company=company,
            location=location,
            salary_min=salary_min,
            salary_max=salary_max,
            skills_required=skills_required,
            deadline=deadline
        )
        db.session.add(job)
        db.session.commit()

        return {'message':'job posted successfully'},201

class EditJob(Resource):
    @jwt_required()
    @recruiter_required
    def put(self,job_id):
        data=request.get_json()
        title=data.get('title')
        description=data.get('description')
        company=data.get('company')
        location=data.get('location')
        salary_min=data.get('salary_min')
        salary_max=data.get('salary_max')
        skills_required=data.get('skills_required')
        deadline=data.get('deadline')
        status=data.get('status')

        if not all([title,description,company,location,deadline]):
            return {'message':'require all details'},400

        job=JobListing.query.get(job_id)
        if not job:
            return {'message':'job not found'},404

        job.title=title
        job.description=description
        job.company=company
        job.location=location
        job.salary_min=salary_min
        job.salary_max=salary_max
        job.skills_required=skills_required
        job.deadline=deadline
        if status:
            job.status=status

        db.session.commit()
        return {'message':'job updated successfully'},200

    @jwt_required()
    @recruiter_required
    def get(self,job_id):
        job=JobListing.query.get(job_id)
        if not job:
            return {'message':'job not found'},404
        job_details={'id':job.id,'title':job.title,'description':job.description,'company':job.company,'location':job.location,'salary_min':job.salary_min,'salary_max':job.salary_max,'skills_required':job.skills_required,'deadline':job.deadline,'status':job.status}
        return {'message':'here are the details','job_details':job_details},200

class DeleteJob(Resource):
    @jwt_required()
    @recruiter_required
    def delete(self,job_id):
        count=Application.query.filter_by(job_id=job_id).count()
        if count>0:
            return {'message':'Cannot delete because job has applications'},409
        obj=JobListing.query.filter_by(id=job_id).first()
        if not obj:
            return {'message':'job not found'},404
        db.session.delete(obj)
        db.session.commit()
        return {'message':'job deleted successfully'},200

class ViewJobs(Resource):
    @jwt_required()
    def get(self):
        sql=text("""
            SELECT j.*,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id) AS total_applications,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id AND a.status='shortlisted') AS shortlisted_count
            FROM JOB_LISTING j WHERE j.status='open'
        """)
        result=db.session.execute(sql)
        jobs=[dict(row._mapping) for row in result]
        return {'message':'here are the details','all_jobs':jobs},200

class MyJobs(Resource):
    @jwt_required()
    @recruiter_required
    def get(self):
        recruiter_id=get_jwt_identity()
        sql=text("""
            SELECT j.*,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id) AS total_applications,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id AND a.status='shortlisted') AS shortlisted_count
            FROM JOB_LISTING j WHERE j.recruiter_id=:rid
        """)
        result=db.session.execute(sql,{'rid':int(recruiter_id)})
        jobs=[dict(row._mapping) for row in result]
        return {'message':'here are the details','my_jobs':jobs},200
