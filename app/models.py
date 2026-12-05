from datetime import datetime
from app import db

class Url(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    long_url=db.Column(db.Text,nullable=False)
    short_code=db.Column(db.String(20),unique=True,index=True,nullable=False)
    clicks=db.Column(db.Integer,default=0)
    created_at=db.Column(db.DateTime,default=datetime.utcnow)