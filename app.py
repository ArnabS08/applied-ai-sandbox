"""Tiny Flask app — applied-ai-sandbox.

Each task in tasks/ asks you to add or fix one piece. The tests in tests/
describe exactly what "done" means.
"""
from __future__ import annotations

from flask import Flask, render_template, request, redirect, url_for
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import init_db, get_user_by_id, verify_user, create_user


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "sandbox-not-a-real-secret"

    # Initialize database
    init_db()

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id):
        return get_user_by_id(user_id)

    # In-memory store for the sandbox. Resets on every restart, which is
    # fine for practice. Real apps use a database.
    app.notes: list[dict] = []  # type: ignore[attr-defined]

    @app.route("/")
    @login_required
    def home():
        user_notes = [n for n in app.notes if n.get("user_id") == current_user.id]
        return render_template("home.html", notes=user_notes)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form.get("username")
            password = request.form.get("password")
            if create_user(username, password):
                return redirect(url_for("login"))
            return render_template("register.html", error="Username already exists")
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username")
            password = request.form.get("password")
            user = verify_user(username, password)
            if user:
                login_user(user)
                return redirect(url_for("home"))
            return render_template("login.html", error="Invalid username or password")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("home"))

    @app.route("/notes/new", methods=["GET", "POST"])
    @login_required
    def new_note():
        if request.method == "POST":
            title = (request.form.get("title") or "").strip()
            body = (request.form.get("body") or "").strip()
            
            errors = {}
            if not title:
                errors["title"] = "Title is required"
            if not body:
                errors["body"] = "Body is required"
            
            if errors:
                return render_template("new_note.html", errors=errors, title=title, body=body)

            app.notes.append({"title": title, "body": body, "user_id": current_user.id})
            return redirect(url_for("home"))
        return render_template("new_note.html")

    @app.route("/notes/<int:idx>/delete", methods=["POST"])
    @login_required
    def delete_note(idx):
        from flask import abort
        user_notes = [n for n in app.notes if n.get("user_id") == current_user.id]
        try:
            target_note = user_notes[idx]
            # Find the actual index in the global list by object identity
            global_idx = -1
            for i, note in enumerate(app.notes):
                if note is target_note:
                    global_idx = i
                    break
            
            if global_idx != -1:
                app.notes.pop(global_idx)
            else:
                abort(404)
        except IndexError:
            abort(404)
        return redirect(url_for("home"))

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5000)
