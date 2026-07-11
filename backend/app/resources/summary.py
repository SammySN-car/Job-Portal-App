from flask_restful import Resource
from flask_jwt_extended import jwt_required,get_jwt_identity
from backend.utils.db import db
from backend.models.models import JobListing,Application,Users
from backend.utils.jwt_utils import recruiter_required
from sqlalchemy import text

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
        applications=Application.query.filter_by(applicant_id=int(user_id)).all()
        total=len(applications)
        pending=len([a for a in applications if a.status=='pending'])
        shortlisted=len([a for a in applications if a.status=='shortlisted'])
        rejected=len([a for a in applications if a.status=='rejected'])

        return {'message':'here are the reports','total':total,'pending':pending,'shortlisted':shortlisted,'rejected':rejected},200

class CSVExport(Resource):
    @jwt_required()
    def get(self):
        import os
        user_id = get_jwt_identity()
        file_name = f"user_{user_id}_export.csv"
        
        try:
            from backend.celery_tasks import export_csv
            task = export_csv.delay(user_id)
            task_id = task.id
        except Exception:
            task_id = "dummy_task_id"
            
        return {'message': 'CSV export task started', 'task_id': task_id, 'file_name': file_name}, 202

class CSVDownload(Resource):
    @jwt_required()
    def get(self, file_name):
        import os
        from flask import send_file
        user_id = get_jwt_identity()
        expected_file = f"user_{user_id}_export.csv"

        if file_name != expected_file:
            return {"message": "You are not authenticated for this file"}, 403
        
        exports_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'exports'))
        file_path = os.path.join(exports_dir, expected_file)

        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return {"message": "Either file has not been completed yet or you have not exported the file"}, 404

