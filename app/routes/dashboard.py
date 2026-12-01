from fastapi import APIRouter, Depends, Request
from sqlalchemy import func

from ..database import get_db
from ..models import STATUSES, Ticket
from ..templating import current_user, render

router = APIRouter()


def status_counts(db) -> dict:
    counts = {status: 0 for status in STATUSES}
    for status, total in db.query(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status).all():
        counts[status] = total
    return counts


@router.get("/dashboard")
def dashboard(request: Request, db=Depends(get_db), user=Depends(current_user)):
    counts = status_counts(db)
    return render(request, "dashboard.html", user=user, counts=counts, total=sum(counts.values()))


@router.get("/api/dashboard")
def dashboard_api(db=Depends(get_db), user=Depends(current_user)):
    return status_counts(db)
