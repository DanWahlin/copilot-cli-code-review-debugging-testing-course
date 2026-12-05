import json

import pytest

import book_app
from books import BookCollection


@pytest.fixture
def library(tmp_path):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps(
            [
                {"title": "Northbound Atlas", "author": "Mara Vale", "year": 2021},
                {"title": "The Quiet Observatory", "author": "Ilan Rivers", "year": 2019, "read": True},
            ]
        ),
        encoding="utf-8",
    )
    app = book_app.create_app({"TESTING": True, "DATA_FILE": path, "SECRET_KEY": "test-key"})
    return app.test_client(), path


def submit(client, **fields):
    client.get("/")
    with client.session_transaction() as state:
        token = state["csrf_token"]
    return client.post(
        "/books", data={"csrf_token": token, **fields}, follow_redirects=True
    )


def test_homepage_shows_collection(library):
    client, _ = library
    response = client.get("/")
    assert response.status_code == 200
    assert b"BookApp" in response.data
    assert b"Northbound Atlas" in response.data
    assert b"The Quiet Observatory" in response.data


def test_search_filters_the_collection(library):
    client, _ = library
    response = client.get("/", query_string={"q": "northbound"})
    assert b"Northbound Atlas" in response.data
    assert b"The Quiet Observatory" not in response.data


def test_add_book_persists_and_shows_confirmation(library):
    client, path = library
    response = submit(client, action="add", title="A New Story", author="A Writer", year="2022")
    assert b"A New Story was added to your collection." in response.data
    assert json.loads(path.read_text(encoding="utf-8"))[-1]["title"] == "A New Story"


def test_invalid_year_reports_error_without_saving(library):
    client, path = library
    original = path.read_text(encoding="utf-8")
    response = submit(client, action="add", title="A New Story", author="A Writer", year="invalid")
    assert b"Enter a valid publication year." in response.data
    assert path.read_text(encoding="utf-8") == original


def test_blank_book_is_reported_without_saving(library):
    client, path = library
    original = path.read_text(encoding="utf-8")
    response = submit(client, action="add", title=" ", author="A Writer", year="2021")
    assert b"Title and author must not be blank." in response.data
    assert path.read_text(encoding="utf-8") == original


def test_remove_book_updates_collection(library):
    client, path = library
    book_id = BookCollection(path).list_books()[0].id
    response = submit(client, action="remove", title="Northbound Atlas", book_id=book_id)
    assert b"Northbound Atlas was removed from your collection." in response.data
    assert [book["title"] for book in json.loads(path.read_text(encoding="utf-8"))] == [
        "The Quiet Observatory"
    ]


def test_stale_tab_removing_an_already_removed_book_reports_it_is_missing(library):
    from html.parser import HTMLParser

    class FormParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.forms = []
            self.form = None

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "form":
                self.form = (attrs, {})
            elif tag == "input" and self.form is not None and attrs.get("type") == "hidden":
                self.form[1][attrs["name"]] = attrs.get("value", "")

        def handle_endtag(self, tag):
            if tag == "form" and self.form is not None:
                self.forms.append(self.form)
                self.form = None

    def removal_form(response):
        assert response.status_code == 200
        parser = FormParser()
        parser.feed(response.get_data(as_text=True))
        matches = [
            (attrs, fields)
            for attrs, fields in parser.forms
            if fields.get("action") == "remove" and fields.get("title") == "Northbound Atlas"
        ]
        assert len(matches) == 1
        attrs, fields = matches[0]
        assert attrs.get("method", "get").lower() == "post"
        return attrs["action"], fields

    client, path = library
    stale_client = client.application.test_client()
    first_page = client.get("/")
    stale_page = stale_client.get("/")
    first_action, first_form = removal_form(first_page)
    stale_action, stale_form = removal_form(stale_page)
    assert first_form["book_id"] == stale_form["book_id"]

    first = client.post(first_action, data=first_form, follow_redirects=True)
    assert b"Northbound Atlas was removed from your collection." in first.data
    after_first_removal = path.read_text(encoding="utf-8")
    assert [book["title"] for book in json.loads(after_first_removal)] == [
        "The Quiet Observatory"
    ]

    stale = stale_client.post(stale_action, data=stale_form, follow_redirects=True)

    assert stale.status_code == 200
    assert b"That book is no longer in your collection." in stale.data
    assert b"Northbound Atlas was removed from your collection." not in stale.data
    assert path.read_text(encoding="utf-8") == after_first_removal


def test_reading_status_can_be_changed(library):
    client, path = library
    book_id = BookCollection(path).list_books()[0].id
    response = submit(client, action="toggle", title="Northbound Atlas", book_id=book_id, read="1")
    assert b"Reading status updated for Northbound Atlas." in response.data
    assert json.loads(path.read_text(encoding="utf-8"))[0]["read"] is True


def test_reading_status_reports_a_missing_book(library):
    client, _ = library
    response = submit(client, action="toggle", title="Missing", book_id="missing", read="1")
    assert b"That book is no longer in your collection." in response.data


def test_actions_target_the_selected_book_with_a_duplicate_title(library):
    client, path = library
    path.write_text(
        json.dumps(
            [
                {"title": "Shared Title", "author": "First Author", "year": 2020},
                {"title": "Shared Title", "author": "Second Author", "year": 2021},
            ]
        ),
        encoding="utf-8",
    )
    first, second = BookCollection(path).list_books()
    submit(client, action="toggle", title=second.title, book_id=second.id, read="1")
    saved = BookCollection(path).list_books()
    assert [book.read for book in saved] == [False, True]
    submit(client, action="remove", title=first.title, book_id=first.id)
    assert [book.author for book in BookCollection(path).list_books()] == ["Second Author"]


@pytest.mark.parametrize("token", ["", "incorrect", "\u00e9"])
def test_post_requires_a_valid_csrf_token(library, token):
    client, path = library
    original = path.read_text(encoding="utf-8")
    client.get("/")
    response = client.post(
        "/books", data={"action": "remove", "title": "Northbound Atlas", "csrf_token": token}
    )
    assert response.status_code == 400
    assert path.read_text(encoding="utf-8") == original


def test_unknown_action_is_rejected(library):
    client, _ = library
    response = submit(client, action="unknown")
    assert response.status_code == 400


def test_book_text_is_escaped(library):
    client, path = library
    path.write_text(
        json.dumps([{"title": "<script>alert(1)</script>", "author": "A Writer", "year": 2020}]),
        encoding="utf-8",
    )
    response = client.get("/")
    assert b"&lt;script&gt;alert(1)&lt;/script&gt;" in response.data
    assert b"<script>alert(1)</script>" not in response.data


def test_data_environment_variable_and_override(tmp_path, monkeypatch):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps([{"title": "From Environment", "author": "A Writer", "year": 2020}]),
        encoding="utf-8",
    )
    monkeypatch.setenv("BOOKAPP_DATA", str(path))
    client = book_app.create_app({"TESTING": True}).test_client()
    assert b"From Environment" in client.get("/").data

    client = book_app.create_app(
        {"TESTING": True, "DATA_FILE": tmp_path / "other.json"}
    ).test_client()
    assert b"From Environment" not in client.get("/").data


def test_invalid_collection_is_reported(library, caplog):
    client, path = library
    path.write_text("{", encoding="utf-8")
    response = client.get("/")
    assert response.status_code == 500
    assert b"We could not open or save your collection." in response.data
    assert "Collection error" in caplog.text


def test_sort_by_title_orders_books(library):
    client, path = library
    books = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(books[::-1]), encoding="utf-8")
    response = client.get("/", query_string={"sort": "title"})
    page = response.data.decode()
    assert page.index("<h3>Northbound Atlas</h3>") < page.index("<h3>The Quiet Observatory</h3>")


@pytest.mark.parametrize(
    ("order", "expected"),
    [
        ("added", ["Northbound Atlas", "The Quiet Observatory", "Atlas of Small Rivers"]),
        ("title", ["Atlas of Small Rivers", "Northbound Atlas", "The Quiet Observatory"]),
        ("author", ["The Quiet Observatory", "Atlas of Small Rivers", "Northbound Atlas"]),
        ("newest", ["Northbound Atlas", "The Quiet Observatory", "Atlas of Small Rivers"]),
        ("unknown", ["Northbound Atlas", "The Quiet Observatory", "Atlas of Small Rivers"]),
    ],
)
def test_every_sort_option_orders_books(library, order, expected):
    client, path = library
    books = json.loads(path.read_text(encoding="utf-8"))
    books.append({"title": "Atlas of Small Rivers", "author": "June Park", "year": 2008})
    path.write_text(json.dumps(books), encoding="utf-8")

    response = client.get("/", query_string={"sort": order})

    assert response.status_code == 200
    page = response.data.decode()
    positions = [page.index(f"<h3>{title}</h3>") for title in expected]
    assert positions == sorted(positions)
