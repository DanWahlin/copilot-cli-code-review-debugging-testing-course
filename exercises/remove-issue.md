# Report when a book does not exist

## Problem

The app says it removed a book even when the book is no longer in the
collection. This is misleading.

## Reproduce

1. Open the collection in two browser tabs.
2. Remove a book in the first tab.
3. Without refreshing the second tab, remove the same book there.

The app reports success in the second tab even though the collection did not
change.

## Expected behavior

Show a clear message that the book was not found instead of reporting success.
Keep the current behavior for a successful removal. Add regression tests for
both paths and confirm that existing tests pass.
