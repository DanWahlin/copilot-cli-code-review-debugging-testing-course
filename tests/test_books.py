import json
from datetime import date

import pytest

from books import BookCollection, CollectionError, InvalidBookError


def test_missing_collection_starts_empty(tmp_path):
    collection = BookCollection(tmp_path / "books.json")
    assert collection.list_books() == []


def test_search_matches_title_ignoring_case(tmp_path):
    collection = BookCollection(tmp_path / "books.json")
    collection.add("Stra\u00dfe Atlas", "An Author", 2021)
    collection.add("Another Book", "An Author", 2020)
    assert [book.title for book in collection.search("STRASSE")] == ["Stra\u00dfe Atlas"]
    assert collection.search("missing") == []


def test_add_persists_a_book(tmp_path):
    path = tmp_path / "books.json"
    BookCollection(path).add("Northbound Atlas", "Mara Vale", 2021)
    book = BookCollection(path).list_books()[0]
    assert (book.title, book.author, book.year, book.read) == (
        "Northbound Atlas", "Mara Vale", 2021, False
    )


@pytest.mark.parametrize(
    "title,author,year",
    [
        ("", "An Author", 2021),
        ("A Title", " ", 2021),
        (None, "An Author", 2021),
        ("A Title", "An Author", True),
        ("A Title", "An Author", 0),
        ("A Title", "An Author", date.today().year + 1),
    ],
)
def test_invalid_book_is_not_saved(tmp_path, title, author, year):
    path = tmp_path / "books.json"
    collection = BookCollection(path)
    with pytest.raises(InvalidBookError):
        collection.add(title, author, year)
    assert collection.list_books() == []
    assert not path.exists()


def test_remove_existing_book(tmp_path):
    path = tmp_path / "books.json"
    collection = BookCollection(path)
    book = collection.add("Northbound Atlas", "Mara Vale", 2021)
    assert collection.remove(book.id)
    assert BookCollection(path).list_books() == []


def test_reading_status_persists_and_missing_book_is_reported(tmp_path):
    path = tmp_path / "books.json"
    collection = BookCollection(path)
    book = collection.add("Northbound Atlas", "Mara Vale", 2021)
    assert collection.set_read(book.id, True)
    assert BookCollection(path).list_books()[0].read is True
    assert not collection.set_read("Missing", True)


def test_failed_status_save_does_not_change_collection(tmp_path, monkeypatch):
    collection = BookCollection(tmp_path / "books.json")
    book = collection.add("Northbound Atlas", "Mara Vale", 2021)

    def fail_replace(source, destination):
        raise OSError("disk unavailable")

    monkeypatch.setattr("books.os.replace", fail_replace)
    with pytest.raises(CollectionError, match="disk unavailable"):
        collection.set_read(book.id, True)
    assert collection.list_books()[0].read is False


def test_legacy_book_ids_are_stable_and_saved(tmp_path):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps(
            [
                {"title": "Shared Title", "author": "First Author", "year": 2020},
                {"title": "Shared Title", "author": "Second Author", "year": 2021},
            ]
        ),
        encoding="utf-8",
    )
    collection = BookCollection(path)
    ids = [book.id for book in collection.list_books()]
    assert len(set(ids)) == 2
    assert [book.id for book in BookCollection(path).list_books()] == ids
    assert collection.set_read(ids[1], True)
    saved = BookCollection(path).list_books()
    assert [book.id for book in saved] == ids
    assert [book.read for book in saved] == [False, True]


def test_failed_save_does_not_change_collection(tmp_path, monkeypatch):
    collection = BookCollection(tmp_path / "books.json")

    def fail_replace(source, destination):
        raise OSError("disk unavailable")

    monkeypatch.setattr("books.os.replace", fail_replace)
    with pytest.raises(CollectionError, match="disk unavailable"):
        collection.add("Northbound Atlas", "Mara Vale", 2021)
    assert collection.list_books() == []
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    "data",
    [
        "{",
        json.dumps({"title": "not a list"}),
        json.dumps([{"title": "A", "author": "B", "year": 2020, "read": "yes"}]),
    ],
)
def test_invalid_collection_reports_error(tmp_path, data):
    path = tmp_path / "books.json"
    path.write_text(data, encoding="utf-8")
    with pytest.raises(CollectionError, match="Cannot read"):
        BookCollection(path)
