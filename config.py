import os

basedir= os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY= os.environ.get("SECRET_KEY","dev-secret_change-me")

    SQLALCHEMY_DATABASE_URI="sqlite:///" + os.path.join(basedir, "urls.db")

    SQLALCHEMY_TRACH_MODIFICATIONS=False