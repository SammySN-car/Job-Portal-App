from flask_restful import Resource
from flask import request
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.utils.http import json_body,text as text_field
from backend.models.models import JobListing,Application
from backend.utils.jwt_utils import recruiter_required
from sqlalchemy import text
import datetime


EDITABLE=('title','description','company','location','salary_min','salary_max','skills_required','deadline')


def _salary(value):
    """None for blank, else a non-negative int. int() alone turned 12.9 into 12 and True into 1."""
    if value in (None,''):
        return None
    if isinstance(value,bool) or isinstance(value,float) and not value.is_integer():
        raise ValueError(value)
    value=int(value)
    if value<0:
        raise ValueError(value)
    return value


def today():
    """Today's date as YYYY-MM-DD. Listing and applying both use this, so they agree on
    whether a deadline has passed (SQLite's date('now') is UTC, date.today() is local)."""
    return datetime.date.today().isoformat()


def _job_fields(data):
    """Clean job fields, or (None, error response)."""
    f={k:data.get(k) for k in EDITABLE+('status',)}
    try:
        for k in ('title','description','company','location','skills_required','deadline'):
            f[k]=text_field(data,k)
    except ValueError as e:
        return None,({'message':str(e)},400)
    if not all([f['title'],f['description'],f['company'],f['location'],f['deadline']]):
        return None,({'message':'require all details'},400)
    try:
        datetime.date.fromisoformat(f['deadline'])
        f['salary_min']=_salary(f['salary_min'])
        f['salary_max']=_salary(f['salary_max'])
    except (TypeError,ValueError):
        return None,({'message':'Check the deadline (YYYY-MM-DD) and salaries (whole numbers, 0 or more)'},400)
    if f['salary_min'] is not None and f['salary_max'] is not None and f['salary_min']>f['salary_max']:
        return None,({'message':'Minimum salary is above the maximum'},400)
    if f['status'] not in (None,'','open','closed'):
        return None,({'message':'status must be open or closed'},400)
    return f,None


def _own_job(job_id):
    """The caller's job, or (None, error response). Recruiters only manage their own listings."""
    job=db.session.get(JobListing,job_id)
    if not job or str(job.recruiter_id)!=str(get_jwt_identity()):
        return None,({'message':'job not found'},404)
    return job,None

class AddJob(Resource):
    @jwt_required()
    @recruiter_required
    def post(self):
        f,error=_job_fields(json_body())
        if error:
            return error
        db.session.add(JobListing(recruiter_id=int(get_jwt_identity()),**{k:f[k] for k in EDITABLE}))
        db.session.commit()

        return {'message':'job posted successfully'},201

class EditJob(Resource):
    @jwt_required()
    @recruiter_required
    def put(self,job_id):
        f,error=_job_fields(json_body())
        if error:
            return error
        job,error=_own_job(job_id)
        if error:
            return error
        for k in EDITABLE:
            setattr(job,k,f[k])
        if f['status']:
            job.status=f['status']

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
        job,error=_own_job(job_id)
        if error:
            return error
        if Application.query.filter_by(job_id=job_id).count():
            return {'message':'Cannot delete because job has applications'},409
        db.session.delete(job)
        db.session.commit()
        return {'message':'job deleted successfully'},200

_JOBS_WITH_COUNTS="""
    SELECT j.*,
        (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id) AS total_applications,
        (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id AND a.status='shortlisted') AS shortlisted_count
    FROM JOB_LISTING j
"""

_SORTS={
    'deadline':'j.deadline, j.id',
    'newest':'j.id DESC',
    'salary':'COALESCE(j.salary_max, j.salary_min, 0) DESC, j.id',
}


def _like(value):
    """Escape LIKE wildcards so a search for '100%' or 'c_' matches those characters literally."""
    return value.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')


def _int_arg(name,minimum=0):
    """Optional non-negative integer query arg; raises ValueError with a readable message."""
    raw=request.args.get(name,'').strip()
    if raw=='':
        return None
    try:
        value=int(raw)
    except ValueError:
        raise ValueError(f'{name} must be a whole number') from None
    if value<minimum:
        raise ValueError(f'{name} must be at least {minimum}')
    return value


class ViewJobs(Resource):
    """Open jobs. Optional filters: q, location, skills (comma separated, matches any whole skill),
    min_salary, max_salary, sort (deadline|newest|salary), and page/per_page for paging."""

    @jwt_required()
    def get(self):
        try:
            min_salary=_int_arg('min_salary')
            max_salary=_int_arg('max_salary')
            page=_int_arg('page',1)
            per_page=_int_arg('per_page',1)
        except ValueError as e:
            return {'message':str(e)},400
        sort=request.args.get('sort','deadline')
        if sort not in _SORTS:
            return {'message':'sort must be one of '+', '.join(_SORTS)},400

        where=["j.status='open'","j.deadline>=:today"]
        params={'today':today()}
        q=request.args.get('q','').strip()
        if q:
            where.append("(j.title LIKE :q ESCAPE '\\' OR j.company LIKE :q ESCAPE '\\'"
                         " OR j.description LIKE :q ESCAPE '\\')")
            params['q']=f'%{_like(q)}%'
        location=request.args.get('location','').strip()
        if location:
            where.append("j.location LIKE :location ESCAPE '\\'")
            params['location']=f'%{_like(location)}%'
        # Match whole skills in the comma-separated list: 'java' must not match 'javascript'.
        skills=[s.strip().lower().replace(' ','') for s in request.args.get('skills','').split(',') if s.strip()]
        if skills:
            listed="(',' || REPLACE(LOWER(COALESCE(j.skills_required,'')),' ','') || ',')"
            where.append('('+' OR '.join(f"{listed} LIKE :skill{i} ESCAPE '\\'" for i in range(len(skills)))+')')
            params.update({f'skill{i}':f'%,{_like(s)},%' for i,s in enumerate(skills)})
        if min_salary is not None:
            # A job qualifies if the top of its range reaches what the applicant wants.
            where.append("COALESCE(j.salary_max, j.salary_min) >= :min_salary")
            params['min_salary']=min_salary
        if max_salary is not None:
            where.append("COALESCE(j.salary_min, j.salary_max) <= :max_salary")
            params['max_salary']=max_salary

        sql=_JOBS_WITH_COUNTS+' WHERE '+' AND '.join(where)+' ORDER BY '+_SORTS[sort]
        body={'message':'here are the details'}
        if page or per_page:
            page,per_page=page or 1,min(per_page or 20,100)
            body.update(page=page,per_page=per_page,
                        total=db.session.execute(text(f'SELECT COUNT(*) FROM ({sql})'),params).scalar())
            sql+=' LIMIT :limit OFFSET :offset'
            params.update(limit=per_page,offset=(page-1)*per_page)
        body['all_jobs']=[dict(row._mapping) for row in db.session.execute(text(sql),params)]
        return body,200

class MyJobs(Resource):
    @jwt_required()
    @recruiter_required
    def get(self):
        sql=text(_JOBS_WITH_COUNTS+' WHERE j.recruiter_id=:rid ORDER BY j.id DESC')
        result=db.session.execute(sql,{'rid':int(get_jwt_identity())})
        return {'message':'here are the details','my_jobs':[dict(row._mapping) for row in result]},200
