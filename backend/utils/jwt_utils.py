from flask_jwt_extended import get_jwt_identity,verify_jwt_in_request
from functools import wraps
from backend.models.models import Users
from backend.utils.db import db


def _role_required(role,label):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args,**kwargs):
            verify_jwt_in_request()
            user=db.session.get(Users,int(get_jwt_identity()))
            if user is None:
                return {'message':'account not found, please log in again'},401
            if user.role!=role:
                return {'message':f'{label} only'},403
            return fn(*args,**kwargs)
        return wrapper
    return decorator


recruiter_required=_role_required('recruiter','recruiters')
applicant_required=_role_required('applicant','applicants')
