# Task 03 — Add User Login

## Goal
Secure the application so only authenticated users can add notes. Use the
`Flask-Login` extension to manage user sessions. Since we don't have a
database, use a hardcoded in-memory user for now (e.g., username `admin`
with password `password`).

## Acceptance criteria
- A new route `/login` renders a login form.
- Submitting the login form with valid credentials (`admin`/`password`)
  logs the user in and redirects to the homepage.
- Submitting with invalid credentials re-renders the login page with an
  error message: **"Invalid username or password"**.
- The `/notes/new` route is protected; unauthenticated users trying to
  access it are redirected to the login page.
- The homepage shows a "Login" link when logged out, and "Logged in as admin"
  plus a "Logout" link when logged in.
- Logging out redirects to the homepage and clears the session.
- All tests in `tests/test_task_03.py` pass.

## Files you'll likely touch
- `app.py` — initialize Flask-Login, add login/logout routes, protect routes
- `templates/home.html` — show login status
- `templates/login.html` — new login form template
- `requirements.txt` — add `Flask-Login`

## Hints
- Use `LoginManager` from `flask_login`.
- Define a simple `User` class that inherits from `UserMixin`.
- Use the `@login_required` decorator to protect routes.
- Flask-Login requires a `user_loader` callback.
- Set `login_manager.login_view = "login"` so unauthorized users are
  redirected to your login route.
