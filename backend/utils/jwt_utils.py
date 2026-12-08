from flask_jwt_extended import get_jwt_identity,verify_jwt_in_request
from functools import wraps
from backend.models.models import Users

def recruiter_required(fn):
    @wraps(fn)
    def wrapper(*args,**kwargs):
        verify_jwt_in_request()
        claims=get_jwt_identity()
        user=Users.query.get(claims)
        if user is None:
            return {'message':'account not found, please log in again'},401
        if user.role!='recruiter':
            return {'message':'recruiters only'},403
        return fn(*args,**kwargs)
    return wrapper

def applicant_required(fn):
    @wraps(fn)
    def wrapper(*args,**kwargs):
        verify_jwt_in_request()
        claims=get_jwt_identity()
        user=Users.query.get(claims)
        if user is None:
            return {'message':'account not found, please log in again'},401
        if user.role!='applicant':
            return {'message':'applicants only'},403
        return fn(*args,**kwargs)
    return wrapper
