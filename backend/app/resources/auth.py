from backend.utils.db import db
from flask import request
from flask_restful import Resource
from werkzeug.security import generate_password_hash,check_password_hash
import datetime
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity
from backend.models.models import Users

class Register(Resource):
    def post(self):
        data=request.get_json()
        full_name=data.get('full_name')
        email_id=data.get('email_id')
        password=data.get('password')
        role=data.get('role')
        resume_link=data.get('resume_link')
        skills=data.get('skills')
        bio=data.get('bio')

        if not all([full_name,email_id,password,role]):
            return {'message':'Require all details'},400
        
        if role not in ['recruiter','applicant']:
            return {'message':'Role must be recruiter or applicant'},400
        
        userd=Users.query.filter_by(email_id=email_id).first()
        if userd:
            return {"message":'User already exist'},409
        
        hashed_password=generate_password_hash(password)
        uses=Users(
            full_name=full_name,email_id=email_id,password=hashed_password,role=role,resume_link=resume_link,skills=skills,bio=bio
        )
        db.session.add(uses)
        db.session.commit()

        return {'message':'registered successfully'},201
    
class Login(Resource):
    def post(self):
        data=request.get_json()
        email_id=data.get('email_id')
        password=data.get('password')

        if not all([email_id,password]):
            return {'message':'require all details'},400
        
        user=Users.query.filter_by(email_id=email_id).first()
        if not user:
            return {"message":'wrong details'},401
        
        if not check_password_hash(user.password,password):
            return {"message":'wrong details'},401
        
        access_token=create_access_token(identity=str(user.id),expires_delta=datetime.timedelta(days=1))
        
        return {'message':'logged in','token':access_token,'role':user.role,'id':user.id},200


class Profile(Resource):
    """The signed-in person's own profile. Skills were set once at signup and could never change."""

    @jwt_required()
    def get(self):
        user=Users.query.get(int(get_jwt_identity()))
        if not user:
            return {'message':'account not found'},404
        return {'profile':{'id':user.id,'full_name':user.full_name,'email_id':user.email_id,'role':user.role,
                           'skills':user.skills or '','bio':user.bio or '','resume_link':user.resume_link or ''}},200

    @jwt_required()
    def put(self):
        user=Users.query.get(int(get_jwt_identity()))
        if not user:
            return {'message':'account not found'},404
        data=request.get_json() or {}
        name=(data.get('full_name') or '').strip()
        if not name:
            return {'message':'name is required'},400
        user.full_name=name
        for field in ('skills','bio','resume_link'):
            if field in data:
                setattr(user,field,(data.get(field) or '').strip())
        db.session.commit()
        return {'message':'profile saved'},200
