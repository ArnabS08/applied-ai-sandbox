"""Tiny Flask app — applied-ai-sandbox.

Each task in tasks/ asks you to add or fix one piece. The tests in tests/
describe exactly what "done" means.
"""
from __future__ import annotations

from flask import Flask, render_template, request, redirect, url_for


def parse_tags(tags_str: str) -> list[str]:
    if not tags_str:
        return []
    return [tag.strip() for tag in tags_str.split(",") if tag.strip()]


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "sandbox-not-a-real-secret"

    # In-memory store for the sandbox. Resets on every restart, which is
    # fine for practice. Real apps use a database.
    app.notes: list[dict] = []  # type: ignore[attr-defined]

    @app.route("/")
    def home():
        tag_filter = request.args.get("tag")
        starred_filter = request.args.get("starred") == "true"
        
        # Collect all unique tags
        all_tags = set()
        for note in app.notes:
            for tag in note.get("tags", []):
                all_tags.add(tag)
            # Ensure 'starred' key exists for existing notes (migration-like)
            if "starred" not in note:
                note["starred"] = False
        sorted_tags = sorted(list(all_tags))

        # Filter notes
        display_notes = []
        for i, note in enumerate(app.notes):
            # Store original index for actions like delete/star
            note_with_idx = note.copy()
            note_with_idx["idx"] = i
            
            # Apply tag filter
            if tag_filter and tag_filter not in note.get("tags", []):
                continue
                
            # Apply starred filter
            if starred_filter and not note.get("starred", False):
                continue
                
            display_notes.append(note_with_idx)

        # Sort: starred notes to the top
        # We use a stable sort or just sort by starred (False=0, True=1) descending
        display_notes.sort(key=lambda x: x.get("starred", False), reverse=True)

        return render_template(
            "home.html", 
            notes=display_notes, 
            unique_tags=sorted_tags, 
            current_tag=tag_filter,
            starred_filter=starred_filter
        )

    @app.route("/notes/new", methods=["GET", "POST"])
    def new_note():
        if request.method == "POST":
            title = (request.form.get("title") or "").strip()
            body = (request.form.get("body") or "").strip()
            tags_str = (request.form.get("tags") or "").strip()
            tags = parse_tags(tags_str)
            # TASK 01 will add validation here.
            app.notes.append({
                "title": title, 
                "body": body, 
                "tags": tags,
                "starred": False
            })
            return redirect(url_for("home"))
        return render_template("new_note.html")

    @app.route("/notes/<int:idx>/toggle-star", methods=["POST"])
    def toggle_star(idx: int):
        try:
            app.notes[idx]["starred"] = not app.notes[idx].get("starred", False)
            return {"success": True, "starred": app.notes[idx]["starred"]}
        except IndexError:
            return {"success": False, "error": "Note not found"}, 404

    @app.route("/notes/<int:idx>/delete", methods=["POST"])
    def delete_note(idx: int):
        try:
            app.notes.pop(idx)
            return redirect(url_for("home"))
        except IndexError:
            from flask import abort
            abort(404)

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5000)
