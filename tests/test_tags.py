import pytest
from app import create_app, parse_tags

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
    })
    return app

@pytest.fixture
def client(app):
    return app.test_client()

def test_parse_tags():
    assert parse_tags("work, urgent , personal") == ["work", "urgent", "personal"]
    assert parse_tags("work,, ,urgent,") == ["work", "urgent"]
    assert parse_tags("") == []
    assert parse_tags(None) == []
    assert parse_tags("   ") == []

def test_note_creation_with_tags(client, app):
    client.post("/notes/new", data={
        "title": "Test Note",
        "body": "Test Body",
        "tags": "work, urgent"
    })
    assert len(app.notes) == 1
    assert app.notes[0]["tags"] == ["work", "urgent"]

def test_tag_filtering(client, app):
    # Seed notes
    app.notes.append({"title": "Work Note", "body": "...", "tags": ["work"]})
    app.notes.append({"title": "Personal Note", "body": "...", "tags": ["personal"]})
    app.notes.append({"title": "Both Note", "body": "...", "tags": ["work", "personal"]})
    app.notes.append({"title": "No Tag Note", "body": "...", "tags": []})

    # Filter by 'work'
    response = client.get("/?tag=work")
    body = response.data.decode()
    assert "Work Note" in body
    assert "Both Note" in body
    assert "Personal Note" not in body
    assert "No Tag Note" not in body

    # Filter by 'personal'
    response = client.get("/?tag=personal")
    body = response.data.decode()
    assert "Personal Note" in body
    assert "Both Note" in body
    assert "Work Note" not in body

    # No filter (All)
    response = client.get("/")
    body = response.data.decode()
    assert "Work Note" in body
    assert "Personal Note" in body
    assert "Both Note" in body
    assert "No Tag Note" in body

def test_unique_tags_display(client, app):
    app.notes.append({"title": "N1", "body": "...", "tags": ["work", "urgent"]})
    app.notes.append({"title": "N2", "body": "...", "tags": ["work", "personal"]})
    
    response = client.get("/")
    body = response.data.decode()
    assert "#work" in body
    assert "#urgent" in body
    assert "#personal" in body
