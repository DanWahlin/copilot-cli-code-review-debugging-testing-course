import json

import pytest

import book_app


def test_list_displays_books(tmp_path, capsys):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps([{"title": "Northbound Atlas", "author": "Mara Vale", "year": 2021}]),
        encoding="utf-8",
    )
    assert book_app.main(["--data", str(path), "list"]) == 0
    assert "Northbound Atlas" in capsys.readouterr().out


def test_add_command_persists_book(tmp_path, capsys):
    path = tmp_path / "books.json"
    assert book_app.main(["--data", str(path), "add", "A Title", "An Author", "2021"]) == 0
    assert "Added: A Title" in capsys.readouterr().out
    assert json.loads(path.read_text(encoding="utf-8"))[0]["title"] == "A Title"


def test_no_command_shows_welcome(capsys):
    assert book_app.main([]) == 0
    assert "SHELFMARK" in capsys.readouterr().out

def test_list_displays_empty_collection(tmp_path, capsys):
    assert book_app.main(["--data", str(tmp_path / "missing.json"), "list"]) == 0
    assert "No books found" in capsys.readouterr().out


def test_corrupt_file_returns_error(tmp_path, capsys):
    path = tmp_path / "books.json"
    path.write_text("{", encoding="utf-8")
    assert book_app.main(["--data", str(path), "list"]) == 1
    assert "Collection error" in capsys.readouterr().err


def test_invalid_book_reports_error(tmp_path, capsys):
    path = tmp_path / "books.json"
    assert book_app.main(["--data", str(path), "add", "", "Mara Vale", "2021"]) == 1
    assert "must not be blank" in capsys.readouterr().err
    assert not path.exists()


def test_search_command_finds_matching_titles(tmp_path, capsys):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps([{"title": "Northbound Atlas", "author": "Mara Vale", "year": 2021}]),
        encoding="utf-8",
    )
    assert book_app.main(["--data", str(path), "search", "northbound"]) == 0
    assert "Northbound Atlas" in capsys.readouterr().out


def test_remove_command_removes_existing_book(tmp_path, capsys):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps([{"title": "Northbound Atlas", "author": "Mara Vale", "year": 2021}]),
        encoding="utf-8",
    )
    assert book_app.main(["--data", str(path), "remove", "Northbound Atlas"]) == 0
    assert "Removed: Northbound Atlas" in capsys.readouterr().out
    assert json.loads(path.read_text(encoding="utf-8")) == []


def test_remove_command_reports_missing_title(tmp_path, capsys):
    path = tmp_path / "books.json"
    original = json.dumps([{"title": "Northbound Atlas", "author": "Mara Vale", "year": 2021}])
    path.write_text(original, encoding="utf-8")
    assert book_app.main(["--data", str(path), "remove", "Not in the collection"]) == 1
    assert "not found" in capsys.readouterr().err.lower()
    assert path.read_text(encoding="utf-8") == original


def test_unknown_command_returns_usage_error():
    with pytest.raises(SystemExit) as exc:
        book_app.main(["not-a-command"])
    assert exc.value.code == 2
