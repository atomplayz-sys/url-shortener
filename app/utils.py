import random
import string
from app.models import Url

CHARS = string.ascii_letters + string.digits

def generate_code(length=6):
    while True:
        code = "".join(random.choices(CHARS, k=length))
        if not Url.query.filter_by(short_code=code).first():
            return code
