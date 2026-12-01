import os

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, RedirectResponse

from ..database import get_db
from ..models import PRIORITIES, STATUSES, Ticket, now
from ..s3_utils import get_attachment_url, local_path, save_attachment, too_large
from ..templating import current_user, render

router = APIRouter()


def _get_ticket(db, ticket_id: int) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.get("/tickets")
def list_tickets(request: Request, status: str | None = None, db=Depends(get_db), user=Depends(current_user)):
    query = db.query(Ticket)
    if status in STATUSES:
        query = query.filter(Ticket.status == status)
    tickets = query.order_by(Ticket.id.desc()).all()
    return render(request, "tickets.html", user=user, tickets=tickets, statuses=STATUSES, current=status)


@router.get("/tickets/new")
def new_ticket_page(request: Request, user=Depends(current_user)):
    return render(request, "new_ticket.html", user=user, priorities=PRIORITIES)


@router.post("/tickets")
def create_ticket(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("Medium"),
    attachment: UploadFile | None = File(None),
    db=Depends(get_db),
    user=Depends(current_user),
):
    title = title.strip()
    has_file = attachment is not None and bool(attachment.filename)
    error = None
    if not title:
        error = "Title is required."
    elif priority not in PRIORITIES:
        error = "Invalid priority."
    elif has_file and too_large(attachment):
        error = "Attachment is too large."
    if error:
        return render(request, "new_ticket.html", status_code=400, user=user, priorities=PRIORITIES, error=error)

    ticket = Ticket(title=title, description=description.strip(), priority=priority, created_by=user.id)
    db.add(ticket)
    db.flush()  # gives the ticket an id before the file is saved
    if has_file:
        ticket.attachment_key = save_attachment(ticket.id, attachment)
    db.commit()
    return RedirectResponse(f"/tickets/{ticket.id}", status_code=303)


@router.get("/tickets/{ticket_id}")
def ticket_detail(request: Request, ticket_id: int, db=Depends(get_db), user=Depends(current_user)):
    ticket = _get_ticket(db, ticket_id)
    return render(request, "ticket_detail.html", user=user, ticket=ticket, statuses=STATUSES)


@router.post("/tickets/{ticket_id}/status")
def advance_status(ticket_id: int, db=Depends(get_db), user=Depends(current_user)):
    ticket = _get_ticket(db, ticket_id)
    position = STATUSES.index(ticket.status)
    if position < len(STATUSES) - 1:
        ticket.status = STATUSES[position + 1]
        ticket.updated_at = now()
        db.commit()
    return RedirectResponse(f"/tickets/{ticket_id}", status_code=303)


@router.get("/tickets/{ticket_id}/attachment")
def download_attachment(ticket_id: int, db=Depends(get_db), user=Depends(current_user)):
    ticket = _get_ticket(db, ticket_id)
    if not ticket.attachment_key:
        raise HTTPException(status_code=404, detail="No attachment")
    url = get_attachment_url(ticket.attachment_key)
    if url:
        return RedirectResponse(url, status_code=302)
    path = local_path(ticket.attachment_key)
    if not path or not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="File missing")
    return FileResponse(path, filename=os.path.basename(path))
