from flask_restful import Resource
from flask import request
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.models.models import JobListing,Application
from backend.utils.jwt_utils import recruiter_required
from sqlalchemy import text
import datetime


def _job_fields(data):
    """Clean job fields, or (None, error response)."""
    f={k:data.get(k) for k in ('title','description','company','location','salary_min','salary_max','skills_required','deadline','status')}
    for k in ('title','description','company','location','skills_required','deadline'):
        f[k]=(f[k] or '').strip() if isinstance(f[k],str) else f[k]
    if not all([f['title'],f['description'],f['company'],f['location'],f['deadline']]):
        return None,({'message':'require all details'},400)
    try:
        datetime.date.fromisoformat(f['deadline'])
        f['salary_min']=int(f['salary_min']) if f['salary_min'] not in (None,'') else None
        f['salary_max']=int(f['salary_max']) if f['salary_max'] not in (None,'') else None
    except (TypeError,ValueError):
        return None,({'message':'Check the deadline (YYYY-MM-DD) and salaries (whole numbers)'},400)
    if f['salary_min'] is not None and f['salary_max'] is not None and f['salary_min']>f['salary_max']:
        return None,({'message':'Minimum salary is above the maximum'},400)
    if f['status'] not in (None,'','open','closed'):
        return None,({'message':'status must be open or closed'},400)
    return f,None


def _own_job(job_id):
    """The caller's job, or (None, error response). Recruiters only manage their own listings."""
    job=JobListing.query.get(job_id)
    if not job or str(job.recruiter_id)!=str(get_jwt_identity()):
        return None,({'message':'job not found'},404)
    return job,None

class AddJob(Resource):
    @jwt_required()
    @recruiter_required
    def post(self):
        f,error=_job_fields(request.get_json() or {})
        if error:
            return error
        title,description,company,location,salary_min,salary_max,skills_required,deadline=(f[k] for k in ('title','description','company','location','salary_min','salary_max','skills_required','deadline'))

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
        f,error=_job_fields(request.get_json() or {})
        if error:
            return error
        job,error=_own_job(job_id)
        if error:
            return error
        title,description,company,location,salary_min,salary_max,skills_required,deadline,status=(f[k] for k in ('title','description','company','location','salary_min','salary_max','skills_required','deadline','status'))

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
        job,error=_own_job(job_id)
        if error:
            return error
        job_details={'id':job.id,'title':job.title,'description':job.description,'company':job.company,'location':job.location,'salary_min':job.salary_min,'salary_max':job.salary_max,'skills_required':job.skills_required,'deadline':job.deadline,'status':job.status}
        return {'message':'here are the details','job_details':job_details},200

class DeleteJob(Resource):
    @jwt_required()
    @recruiter_required
    def delete(self,job_id):
        _,error=_own_job(job_id)
        if error:
            return error
        count=Application.query.filter_by(job_id=job_id).count()
        if count>0:
            return {'message':'Cannot delete because job has applications'},409
        obj=JobListing.query.get(job_id)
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
            FROM JOB_LISTING j
            WHERE j.status='open' AND j.deadline>=date('now')
            ORDER BY j.deadline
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
            ORDER BY j.id DESC
        """)
        result=db.session.execute(sql,{'rid':int(recruiter_id)})
        jobs=[dict(row._mapping) for row in result]
        return {'message':'here are the details','my_jobs':jobs},200
