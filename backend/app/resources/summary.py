from flask import send_file
from flask_restful import Resource
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.models.models import Application
from backend.utils.jwt_utils import recruiter_required
from sqlalchemy import text
import csv
import os

class RecruiterSummary(Resource):
    @jwt_required()
    @recruiter_required
    def get(self):
        recruiter_id=get_jwt_identity()

        apps_per_job=text("""
            SELECT j.title,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id) as total,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id AND a.status='pending') as pending,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id AND a.status='shortlisted') as shortlisted,
                (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id=j.id AND a.status='rejected') as rejected
            FROM JOB_LISTING j WHERE j.recruiter_id=:rid
        """)
        result=db.session.execute(apps_per_job,{'rid':int(recruiter_id)})
        apps_data=[dict(row._mapping) for row in result]

        return {'message':'here are the reports','apps_per_job':apps_data},200

class ApplicantSummary(Resource):
    @jwt_required()
    def get(self):
        user_id=get_jwt_identity()
        counts={'pending':0,'shortlisted':0,'rejected':0}
        for a in Application.query.filter_by(applicant_id=int(user_id)).all():
            counts[a.status]+=1
        return {'message':'here are the reports','total':sum(counts.values()),**counts},200

EXPORTS_DIR=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..','exports'))


def write_export(user_id):
    """Write the applicant's applications to exports/user_<id>_export.csv."""
    os.makedirs(EXPORTS_DIR,exist_ok=True)
    path=os.path.join(EXPORTS_DIR,f"user_{user_id}_export.csv")
    with open(path,'w',newline='',encoding='utf-8') as fh:
        out=csv.writer(fh)
        out.writerow(['job','company','location','applied_at','status'])
        for a in Application.query.filter_by(applicant_id=int(user_id)).order_by(Application.id).all():
            j=a.job
            out.writerow([j.title if j else '',j.company if j else '',j.location if j else '',a.applied_at,a.status])
    return path


class CSVExport(Resource):
    @jwt_required()
    def get(self):
        user_id = get_jwt_identity()
        # Written synchronously: there is no Celery worker wired up yet.
        write_export(user_id)
        return {'message': 'CSV export ready', 'file_name': f"user_{user_id}_export.csv"}, 202

class CSVDownload(Resource):
    @jwt_required()
    def get(self, file_name):
        user_id = get_jwt_identity()
        expected_file = f"user_{user_id}_export.csv"

        if file_name != expected_file:
            return {"message": "You are not authenticated for this file"}, 403
        
        file_path = os.path.join(EXPORTS_DIR, expected_file)

        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        return {"message": "Either file has not been completed yet or you have not exported the file"}, 404

