"""A local web app for managing a book collection."""

import os
import secrets
from datetime import date
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

from books import DEFAULT_SORT, SORTERS, BookCollection, CollectionError, InvalidBookError, sort_books


ROOT = Path(__file__).resolve().parent


def add_book(collection):
    try:
        year = int(request.form.get("year", ""))
    except ValueError:
        flash("Enter a valid publication year.", "error")
        return

    try:
        book = collection.add(
            request.form.get("title", ""),
            request.form.get("author", ""),
            year,
        )
    except InvalidBookError as exc:
        flash(str(exc), "error")
        return
    flash(f"{book.title} was added to your collection.", "success")


def remove_book(collection: BookCollection) -> None:
    title = request.form.get("title", "")
    if collection.remove(request.form.get("book_id", "")):
        flash(f"{title} was removed from your collection.", "success")
    else:
        flash("That book is no longer in your collection.", "error")


def update_reading_status(collection):
    title = request.form.get("title", "")
    read = request.form.get("read")
    if read not in {"0", "1"}:
        abort(400, "Invalid reading status.")
    if collection.set_read(request.form.get("book_id", ""), read == "1"):
        flash(f"Reading status updated for {title}.", "success")
    else:
        flash("That book is no longer in your collection.", "error")


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=secrets.token_hex(32),
        DATA_FILE=Path(os.environ.get("BOOKAPP_DATA", ROOT / "data.json")),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if config is not None:
        app.config.update(config)

    @app.get("/")
    def index():
        collection = BookCollection(app.config["DATA_FILE"])
        all_books = collection.list_books()
        query = request.args.get("q", "").strip()
        books = collection.search(query) if query else all_books
        order = request.args.get("sort", DEFAULT_SORT)
        if order not in SORTERS:
            order = DEFAULT_SORT
        books = sort_books(books, order)
        read_count = sum(book.read for book in all_books)
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return render_template(
            "index.html",
            books=books,
            query=query,
            order=order,
            total_count=len(all_books),
            read_count=read_count,
            unread_count=len(all_books) - read_count,
            current_year=date.today().year,
            csrf_token=session["csrf_token"],
        )

    @app.post("/books")
    def manage_books():
        expected = session.get("csrf_token")
        supplied = request.form.get("csrf_token", "")
        if (
            not isinstance(expected, str)
            or not expected
            or not expected.isascii()
            or not supplied.isascii()
            or not secrets.compare_digest(expected, supplied)
        ):
            abort(400, "Invalid form submission. Refresh the page and try again.")

        collection = BookCollection(app.config["DATA_FILE"])
        actions = {
            "add": add_book,
            "remove": remove_book,
            "toggle": update_reading_status,
        }
        handler = actions.get(request.form.get("action"))
        if handler is None:
            abort(400, "Unknown book action.")
        handler(collection)
        return redirect(url_for("index"), code=303)

    @app.errorhandler(CollectionError)
    def collection_error(error):
        app.logger.error("Collection error: %s", error)
        return render_template("error.html"), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
