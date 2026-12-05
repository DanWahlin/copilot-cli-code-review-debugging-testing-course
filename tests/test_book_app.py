import json

import book_app


def test_welcome_displays_app_name(capsys):
    assert book_app.main([]) == 0
    assert "BookApp" in capsys.readouterr().out


def test_data_environment_variable_and_override(tmp_path, monkeypatch, capsys):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps([{"title": "Northbound Atlas", "author": "Mara Vale", "year": 2021}]),
        encoding="utf-8",
    )
    monkeypatch.setenv("BOOKAPP_DATA", str(path))

    assert book_app.main(["list"]) == 0
    assert "Northbound Atlas" in capsys.readouterr().out
    assert book_app.main(["--data", str(tmp_path / "missing.json"), "list"]) == 0
    assert "No books found" in capsys.readouterr().out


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
