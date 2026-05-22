import pytest
from flask_login import current_user

def test_unauthorized_redirect(client):
    """Accessing /notes/new while logged out should redirect to /login."""
    response = client.get("/notes/new")
    assert response.status_code == 302
    assert "/login" in response.location

def test_login_page_renders(client):
    """The /login page should render a form."""
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Login" in response.data
    assert b'<form' in response.data

def test_valid_login(client):
    """Logging in with admin/password should succeed and redirect home."""
    response = client.post("/login", data={
        "username": "admin",
        "password": "password"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Logged in as <strong>admin</strong>" in response.data
    assert b"Logout" in response.data

def test_invalid_login(client):
    """Logging in with bad credentials should show an error."""
    response = client.post("/login", data={
        "username": "admin",
        "password": "wrongpassword"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid username or password" in response.data
    assert b"Logged in as admin" not in response.data

def test_logout(client):
    """Logging out should clear the session and redirect home."""
    # First log in
    client.post("/login", data={
        "username": "admin",
        "password": "password"
    })
    
    # Then log out
    response = client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"Login" in response.data
    assert b"Logged in as admin" not in response.data

def test_homepage_redirects_when_logged_out(client):
    """Homepage should redirect to /login when logged out."""
    response = client.get("/")
    assert response.status_code == 302
    assert "/login" in response.location
