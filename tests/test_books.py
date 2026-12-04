import json
from datetime import date

import pytest

from books import BookCollection, CollectionError, InvalidBookError


def test_missing_collection_starts_empty(tmp_path):
    collection = BookCollection(tmp_path / "books.json")
    assert collection.list_books() == []


def test_add_persists_a_book(tmp_path):
    path = tmp_path / "books.json"
    BookCollection(path).add("Northbound Atlas", "Mara Vale", 2021)
    book = BookCollection(path).list_books()[0]
    assert (book.title, book.author, book.year, book.read) == (
        "Northbound Atlas", "Mara Vale", 2021, False
    )


def test_search_matches_title_without_case_sensitivity(tmp_path):
    collection = BookCollection(tmp_path / "books.json")
    collection.add("Northbound Atlas", "Mara Vale", 2021)
    collection.add("Northbound Atlas: Field Notes", "Mara Vale", 2024)
    assert len(collection.search("northbound")) == 2
    assert collection.search("not a title") == []


def test_search_empty_collection(tmp_path):
    assert BookCollection(tmp_path / "books.json").search("northbound") == []


def test_remove_existing_book(tmp_path):
    path = tmp_path / "books.json"
    collection = BookCollection(path)
    collection.add("Northbound Atlas", "Mara Vale", 2021)
    assert collection.remove("Northbound Atlas")
    assert BookCollection(path).list_books() == []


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
    "title,author,year",
    [("", "Mara Vale", 2021), ("Title", "  ", 2021), ("Title", "Author", 0),
     (None, "Author", 2021), (b"Title", "Author", 2021),
     ("Title", "Author", True), ("Title", "Author", 2021.5),
     ("Title", "Author", float("nan")),
     ("Title", "Author", date.today().year + 1)],
)
def test_add_rejects_invalid_book(tmp_path, title, author, year):
    collection = BookCollection(tmp_path / "books.json")
    with pytest.raises(InvalidBookError):
        collection.add(title, author, year)
    assert collection.list_books() == []
    assert not collection.path.exists()


@pytest.mark.parametrize("data", ["{", json.dumps({"title": "not a list"})])
def test_invalid_collection_reports_error(tmp_path, data):
    path = tmp_path / "books.json"
    path.write_text(data, encoding="utf-8")
    with pytest.raises(CollectionError, match="Cannot read"):
        BookCollection(path)
