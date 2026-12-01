from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from ..database import get_db
from ..models import User
from ..security import hash_password, verify_password
from ..templating import render

router = APIRouter()


@router.get("/")
def home():
    return RedirectResponse("/dashboard", status_code=303)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/login")
def login_page(request: Request):
    return render(request, "login.html")


@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db=Depends(get_db)):
    user = db.query(User).filter(User.username == username.strip()).first()
    if user is None or not verify_password(password, user.password_hash):
        return render(request, "login.html", status_code=400, error="Invalid username or password.")
    request.session["user_id"] = user.id
    return RedirectResponse("/dashboard", status_code=303)


@router.get("/register")
def register_page(request: Request):
    return render(request, "register.html")


@router.post("/register")
def register(request: Request, username: str = Form(...), password: str = Form(...), db=Depends(get_db)):
    username = username.strip()
    error = None
    if not 3 <= len(username) <= 50:
        error = "Username must be 3 to 50 characters."
    elif len(password) < 8:
        error = "Password must be at least 8 characters."
    elif db.query(User).filter(User.username == username).first():
        error = "That username is already taken."
    if error:
        return render(request, "register.html", status_code=400, error=error)
    user = User(username=username, password_hash=hash_password(password))
    db.add(user)
    db.commit()
    request.session["user_id"] = user.id
    return RedirectResponse("/dashboard", status_code=303)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
