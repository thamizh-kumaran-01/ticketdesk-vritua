import uuid


def register(client, password="password123"):
    username = "user_" + uuid.uuid4().hex[:8]
    response = client.post("/register", data={"username": username, "password": password})
    assert response.status_code == 200
    return username


def create_ticket(client, title="Printer not working", **extra):
    data = {"title": title, "description": "Third floor printer", "priority": "High"}
    response = client.post("/tickets", data=data, **extra)
    assert response.status_code == 200
    return str(response.url).rstrip("/").split("/")[-1]


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_login_required(client):
    response = client.get("/tickets")
    assert str(response.url).endswith("/login")


def test_wrong_password_shows_error(client):
    username = register(client)
    client.post("/logout")
    response = client.post("/login", data={"username": username, "password": "wrong-password"})
    assert response.status_code == 400
    assert "Invalid username or password" in response.text


def test_login_works(client):
    username = register(client)
    client.post("/logout")
    response = client.post("/login", data={"username": username, "password": "password123"})
    assert response.status_code == 200
    assert "Dashboard" in response.text


def test_duplicate_username_rejected(client):
    username = register(client)
    client.post("/logout")
    response = client.post("/register", data={"username": username, "password": "password123"})
    assert response.status_code == 400


def test_ticket_status_flow_and_dashboard(client):
    register(client)
    before = client.get("/api/dashboard").json()
    ticket_id = create_ticket(client)

    assert "Printer not working" in client.get("/tickets").text
    assert client.get("/api/dashboard").json()["Open"] == before["Open"] + 1

    for expected in ["In Progress", "Resolved", "Closed"]:
        page = client.post(f"/tickets/{ticket_id}/status")
        assert expected in page.text

    # Closed is the last stage and must not change further
    assert "This ticket is closed" in client.post(f"/tickets/{ticket_id}/status").text
    after = client.get("/api/dashboard").json()
    assert after["Closed"] == before["Closed"] + 1
    assert after["Open"] == before["Open"]


def test_attachment_saved_and_downloaded(client):
    register(client)
    ticket_id = create_ticket(client, files={"attachment": ("note.txt", b"hello", "text/plain")})
    response = client.get(f"/tickets/{ticket_id}/attachment")
    assert response.status_code == 200
    assert response.content == b"hello"


def test_empty_title_rejected(client):
    register(client)
    response = client.post("/tickets", data={"title": "   ", "description": "x", "priority": "Low"})
    assert response.status_code == 400
