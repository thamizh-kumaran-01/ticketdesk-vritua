import os

from fastapi import Depends, Request
from fastapi.templating import Jinja2Templates

from .database import get_db
from .models import User

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


def render(request: Request, name: str, status_code: int = 200, **context):
    context.setdefault("user", None)
    return templates.TemplateResponse(request, name, context, status_code=status_code)


class LoginRequired(Exception):
    pass


def current_user(request: Request, db=Depends(get_db)) -> User:
    user_id = request.session.get("user_id")
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise LoginRequired()
    return user
