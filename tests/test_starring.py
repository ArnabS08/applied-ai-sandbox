import pytest
from app import create_app

@pytest.fixture
def app():
    app = create_app()
    app.config.update({"TESTING": True})
    return app

@pytest.fixture
def client(app):
    return app.test_client()

def test_note_defaults_to_unstarred(client, app):
    client.post("/notes/new", data={"title": "Test", "body": "Body"})
    assert len(app.notes) == 1
    assert app.notes[0]["starred"] is False

def test_toggle_star(client, app):
    app.notes.append({"title": "N1", "body": "B1", "starred": False})
    
    # Toggle on
    r = client.post("/notes/0/toggle-star")
    assert r.status_code == 200
    assert r.get_json()["starred"] is True
    assert app.notes[0]["starred"] is True
    
    # Toggle off
    r = client.post("/notes/0/toggle-star")
    assert r.status_code == 200
    assert r.get_json()["starred"] is False
    assert app.notes[0]["starred"] is False

def test_toggle_star_invalid_index(client, app):
    r = client.post("/notes/99/toggle-star")
    assert r.status_code == 404
    assert r.get_json()["success"] is False

def test_star_filtering(client, app):
    app.notes.append({"title": "Starred", "body": "...", "starred": True})
    app.notes.append({"title": "Unstarred", "body": "...", "starred": False})
    
    # Filter by starred
    r = client.get("/?starred=true")
    body = r.data.decode()
    assert "Starred" in body
    assert "Unstarred" not in body
    
    # All notes
    r = client.get("/")
    body = r.data.decode()
    assert "Starred" in body
    assert "Unstarred" in body

def test_star_sorting(client, app):
    app.notes.append({"title": "Unstarred Note A", "body": "...", "starred": False})
    app.notes.append({"title": "Starred Note B", "body": "...", "starred": True})
    app.notes.append({"title": "Unstarred Note C", "body": "...", "starred": False})
    
    r = client.get("/")
    body = r.data.decode()
    # "Starred Note B" should appear before the unstarred ones
    pos_b = body.find("<h3>Starred Note B</h3>")
    pos_a = body.find("<h3>Unstarred Note A</h3>")
    pos_c = body.find("<h3>Unstarred Note C</h3>")
    
    assert pos_b != -1
    assert pos_a != -1
    assert pos_c != -1
    assert pos_b < pos_a
    assert pos_b < pos_c

def test_starred_empty_state(client, app):
    app.notes.append({"title": "Unstarred", "body": "...", "starred": False})
    
    r = client.get("/?starred=true")
    body = r.data.decode()
    assert "No starred notes yet." in body
    assert "Unstarred" not in body
