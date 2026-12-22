from backend.utils.db import db
from flask import request
from flask_restful import Resource
from werkzeug.security import generate_password_hash,check_password_hash
import datetime
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity
from backend.models.models import Users
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from backend.utils.http import json_body,text
import os
import re
import time

EMAIL_RE=re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

# Failed logins per (client ip, email). In-memory, so it resets on restart and is per process.
LOGIN_MAX_FAILURES=int(os.getenv('LOGIN_MAX_FAILURES','5'))
LOGIN_WINDOW_SECONDS=int(os.getenv('LOGIN_WINDOW_SECONDS','300'))
_failed_logins={}


def _recent_failures(key):
    cutoff=time.monotonic()-LOGIN_WINDOW_SECONDS
    attempts=[t for t in _failed_logins.get(key,[]) if t>cutoff]
    if attempts:
        _failed_logins[key]=attempts
    else:
        # Drop expired keys, or every email ever tried stays in memory.
        _failed_logins.pop(key,None)
    return attempts

class Register(Resource):
    def post(self):
        data=json_body()
        try:
            full_name=text(data,'full_name')
            email_id=text(data,'email_id')
            resume_link=text(data,'resume_link')
            skills=text(data,'skills')
            bio=text(data,'bio')
        except ValueError as e:
            return {'message':str(e)},400
        password=data.get('password')
        role=data.get('role')

        if not all([full_name,email_id,password,role]) or not isinstance(password,str):
            return {'message':'Require all details'},400
        
        if role not in ['recruiter','applicant']:
            return {'message':'Role must be recruiter or applicant'},400

        if not EMAIL_RE.match(email_id):
            return {'message':'Enter a valid email address'},400

        if Users.query.filter(func.lower(Users.email_id)==email_id.lower()).first():
            return {"message":'User already exist'},409
        
        db.session.add(Users(
            full_name=full_name,email_id=email_id,password=generate_password_hash(password),role=role,
            resume_link=resume_link,skills=skills,bio=bio
        ))
        try:
            db.session.commit()
        except IntegrityError:
            # Two simultaneous sign-ups with the same email: the unique column rejects the second.
            db.session.rollback()
            return {"message":'User already exist'},409

        return {'message':'registered successfully'},201
    
class Login(Resource):
    def post(self):
        data=json_body()
        email_id=data.get('email_id')
        password=data.get('password')

        if not (isinstance(email_id,str) and isinstance(password,str) and email_id.strip() and password):
            return {'message':'require all details'},400
        # Sign-up strips the email and treats it case-insensitively, so log-in must too.
        email_id=email_id.strip().lower()

        key=(request.remote_addr,email_id)
        if len(_recent_failures(key))>=LOGIN_MAX_FAILURES:
            return {'message':'Too many failed attempts. Try again in a few minutes.'},429

        user=Users.query.filter(func.lower(Users.email_id)==email_id).first()
        if not user or not check_password_hash(user.password,password):
            _failed_logins.setdefault(key,[]).append(time.monotonic())
            return {"message":'wrong details'},401
        _failed_logins.pop(key,None)
        
        access_token=create_access_token(identity=str(user.id),expires_delta=datetime.timedelta(days=1))
        
        return {'message':'logged in','token':access_token,'role':user.role,'id':user.id},200


class Profile(Resource):
    """The signed-in person's own profile."""

    @jwt_required()
    def get(self):
        user=db.session.get(Users,int(get_jwt_identity()))
        if not user:
            return {'message':'account not found'},404
        return {'profile':{'id':user.id,'full_name':user.full_name,'email_id':user.email_id,'role':user.role,
                           'skills':user.skills or '','bio':user.bio or '','resume_link':user.resume_link or ''}},200

    @jwt_required()
    def put(self):
        user=db.session.get(Users,int(get_jwt_identity()))
        if not user:
            return {'message':'account not found'},404
        data=json_body()
        try:
            name=text(data,'full_name')
            updates={field:text(data,field) for field in ('skills','bio','resume_link') if field in data}
        except ValueError as e:
            return {'message':str(e)},400
        if not name:
            return {'message':'name is required'},400
        user.full_name=name
        for field,value in updates.items():
            setattr(user,field,value)
        db.session.commit()
        return {'message':'profile saved'},200
