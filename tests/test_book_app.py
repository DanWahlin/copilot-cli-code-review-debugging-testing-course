import json

import book_app


def test_list_displays_books(tmp_path, capsys):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps([{"title": "Northbound Atlas", "author": "Mara Vale", "year": 2021}]),
        encoding="utf-8",
    )
    assert book_app.main(["--data", str(path), "list"]) == 0
    assert "Northbound Atlas" in capsys.readouterr().out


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
