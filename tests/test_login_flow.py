import pytest
from models import create_user

def test_user_registration_and_login(client):
    # Register a new user
    response = client.post("/register", data={
        "username": "newuser",
        "password": "newpassword"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Login" in response.data

    # Login with the new user
    response = client.post("/login", data={
        "username": "newuser",
        "password": "newpassword"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Logged in as <strong>newuser</strong>" in response.data

def test_user_note_isolation(client, app):
    # Create two users
    create_user("user1", "pass1")
    create_user("user2", "pass2")

    # Log in as user1 and create a note
    client.post("/login", data={"username": "user1", "password": "pass1"})
    client.post("/notes/new", data={"title": "User1 Note", "body": "Secret 1"})
    client.get("/logout")

    # Log in as user2 and create a note
    client.post("/login", data={"username": "user2", "password": "pass2"})
    client.post("/notes/new", data={"title": "User2 Note", "body": "Secret 2"})

    # User2 should only see their own note
    response = client.get("/")
    assert b"User2 Note" in response.data
    assert b"User1 Note" not in response.data

    # Log out and log in as user1
    client.get("/logout")
    client.post("/login", data={"username": "user1", "password": "pass1"})

    # User1 should only see their own note
    response = client.get("/")
    assert b"User1 Note" in response.data
    assert b"User2 Note" not in response.data

def test_registration_duplicate_username(client):
    create_user("duplicate", "pass")
    response = client.post("/register", data={
        "username": "duplicate",
        "password": "newpass"
    })
    assert b"Username already exists" in response.data
