# Report when a book does not exist

## Problem

When I run `remove` with a title that is not in the collection, the app says
that it removed the book. This is misleading.

## Reproduce

```shell
python book_app.py remove "A Title That Is Not In The Collection"
```

The app reports success even though the collection did not change.

## Expected behavior

Report that the title was not found and return a nonzero exit status. Keep the
current behavior for a successful removal. Add regression tests for both paths
and confirm that existing tests pass.
